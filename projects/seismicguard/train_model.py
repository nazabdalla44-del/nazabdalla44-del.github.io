"""
Project Seismic Guard
Strategy 1: KNN-Forest Spatial Intensity Pipeline
-------------------------------------------------
Stage 1 (KNN): Computes the Local Seismic Impact Index (ILSI) — an
               UNSUPERVISED, distance-weighted summary of geological
               severity (peak_ground_acceleration + soil_liquefaction_index)
               among the K nearest neighbors in geological space.
               IMPORTANT: this never looks at damage_grade (the target).
Stage 2 (RF):  Trained on structural features + ILSI, using ONLY
               out-of-fold (OOF) ILSI values during cross-validation,
               never on held-out test data, to avoid leakage.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import StratifiedKFold, GridSearchCV
from sklearn.neighbors import NearestNeighbors
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.metrics import accuracy_score, f1_score, confusion_matrix
from sklearn.base import BaseEstimator, TransformerMixin
import joblib
import time

RANDOM_STATE = 42
np.random.seed(RANDOM_STATE)

# ==========================================
# PHASE I: DATASET GENERATION
# ==========================================
print("Step 1: Generating 5,000 records...")
n_samples = 5000

data = {
    'distance_epicenter': np.random.uniform(5, 150, n_samples),
    'peak_ground_acceleration': np.random.uniform(0.1, 1.2, n_samples),
    'soil_liquefaction_index': np.random.uniform(0, 1, n_samples),
    'seismic_wave_frequency': np.random.uniform(0.5, 10, n_samples),
    'age_of_building': np.random.randint(1, 100, n_samples),
    'construction_material': np.random.choice(
        ['Brick', 'Concrete', 'Wood', 'Steel', 'Mixed'], n_samples),
    'foundation_type': np.random.choice(
        ['Shallow', 'Pile', 'Raft', 'Strip'], n_samples),
    'number_of_floors': np.random.randint(1, 21, n_samples),
    'structural_irregularity_flag': np.random.choice([0, 1], n_samples),
}

df = pd.DataFrame(data)

# Severity score used ONLY to generate plausible synthetic labels.
# Material/foundation/irregularity modifiers make it depend on structural
# fields too (not just geology), which is realistic and avoids a target
# that Stage 1 could trivially reconstruct from geology alone.
material_risk = df['construction_material'].map(
    {'Wood': 1.3, 'Brick': 1.15, 'Mixed': 1.0, 'Concrete': 0.85, 'Steel': 0.7}
)
foundation_risk = df['foundation_type'].map(
    {'Shallow': 1.2, 'Strip': 1.05, 'Raft': 0.95, 'Pile': 0.8}
)

score = (
    (1 / df['distance_epicenter']) * 60
    + df['peak_ground_acceleration'] * 12
    + df['soil_liquefaction_index'] * 6
    + df['age_of_building'] * 0.04
    + df['structural_irregularity_flag'] * 3
) * material_risk * foundation_risk

df['damage_grade'] = pd.qcut(score, 3, labels=['Green', 'Yellow', 'Red'])
df.to_csv('seismic_dataset.csv', index=False)

class_counts = df['damage_grade'].value_counts()
print("Class balance:\n", class_counts)
print("Dataset created successfully! Saved to seismic_dataset.csv\n")

# ==========================================
# PREPROCESSING
# ==========================================
le_material = LabelEncoder()
le_foundation = LabelEncoder()
df_encoded = df.copy()
df_encoded['construction_material'] = le_material.fit_transform(df['construction_material'])
df_encoded['foundation_type'] = le_foundation.fit_transform(df['foundation_type'])

target_encoder = LabelEncoder()
y_all = pd.Series(target_encoder.fit_transform(df_encoded['damage_grade']),
                   index=df_encoded.index)  # Green=0, Red=1, Yellow=2 (order from encoder.classes_)
X = df_encoded.drop('damage_grade', axis=1)

GEO_COLS = ['distance_epicenter', 'peak_ground_acceleration',
            'soil_liquefaction_index', 'seismic_wave_frequency']


# ==========================================
# STAGE 1: ILSI EXTRACTOR (UNSUPERVISED — NEVER SEES y)
# ==========================================
class ILSIExtractor(BaseEstimator, TransformerMixin):
    """
    Computes the Local Seismic Impact Index (ILSI):
    a distance-weighted average of (peak_ground_acceleration +
    soil_liquefaction_index) across the K nearest neighbors in
    geological feature space.

    This is UNSUPERVISED — fit() never receives or uses the target
    (damage_grade). It only learns the geometry of the geological
    feature space from training data, then scores any point (including
    unseen ones) based on how seismically intense its neighborhood is.
    """

    def __init__(self, k=10):
        self.k = k

    def fit(self, X, y=None):
        geo = X[GEO_COLS].values
        self.scaler_ = StandardScaler().fit(geo)
        geo_scaled = self.scaler_.transform(geo)

        # Severity signal used for the index — physical fields ONLY.
        self.severity_ = (X['peak_ground_acceleration'].values
                           + X['soil_liquefaction_index'].values)

        self.nn_ = NearestNeighbors(n_neighbors=self.k).fit(geo_scaled)
        self._train_geo_scaled = geo_scaled
        return self

    def transform(self, X):
        geo = X[GEO_COLS].values
        geo_scaled = self.scaler_.transform(geo)

        distances, indices = self.nn_.kneighbors(geo_scaled)
        # Inverse-distance weights (avoid div-by-zero)
        weights = 1.0 / (distances + 1e-6)
        weights /= weights.sum(axis=1, keepdims=True)

        neighbor_severity = self.severity_[indices]          # (n, k)
        ilsi = np.sum(neighbor_severity * weights, axis=1)    # (n,)
        return ilsi.reshape(-1, 1)

    def fit_transform(self, X, y=None):
        self.fit(X, y)
        # IMPORTANT: when called on the *training* fold this still uses
        # the neighbors-of-self, which is fine since y is never touched;
        # OOF transform (below) is what actually matters for leakage.
        return self.transform(X)


# ==========================================
# STAGE 1 HYPERPARAMETER SEARCH (k for KNN)
# Done via a small manual grid since ILSIExtractor has no native score();
# we score candidate k values by how well Stage 2 performs downstream.
# ==========================================
print("Step 2: Searching Stage 1 hyperparameter (k) and Stage 2 (Random Forest)...\n")

k_candidates = [5, 10, 15, 20]
rf_param_grid = {
    'n_estimators': [100, 200],
    'max_depth': [None, 10, 20],
    'min_samples_leaf': [1, 3],
}

skf_outer = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)

best_k = None
best_k_score = -np.inf
k_search_log = []

for k in k_candidates:
    fold_accs = []
    for train_idx, val_idx in skf_outer.split(X, y_all):
        X_train, X_val = X.iloc[train_idx], X.iloc[val_idx]
        y_train, y_val = y_all.iloc[train_idx], y_all.iloc[val_idx]

        extractor = ILSIExtractor(k=k).fit(X_train)
        ilsi_train = extractor.transform(X_train)
        ilsi_val = extractor.transform(X_val)

        rf_quick = RandomForestClassifier(n_estimators=100, random_state=RANDOM_STATE)
        rf_quick.fit(np.hstack([X_train.values, ilsi_train]), y_train)
        preds = rf_quick.predict(np.hstack([X_val.values, ilsi_val]))
        fold_accs.append(accuracy_score(y_val, preds))

    mean_acc = np.mean(fold_accs)
    k_search_log.append((k, mean_acc))
    print(f"  k={k:>2} -> mean CV accuracy = {mean_acc:.4f}")
    if mean_acc > best_k_score:
        best_k_score = mean_acc
        best_k = k

print(f"\nBest k for Stage 1 ILSI extractor: {best_k} (acc={best_k_score:.4f})\n")

# GridSearchCV for Stage 2 (Random Forest) — fit on full data + ILSI
# computed with the chosen k, purely to pick RF hyperparameters.
full_extractor_for_search = ILSIExtractor(k=best_k).fit(X)
ilsi_full = full_extractor_for_search.transform(X)
X_for_search = np.hstack([X.values, ilsi_full])

grid_search = GridSearchCV(
    RandomForestClassifier(random_state=RANDOM_STATE),
    rf_param_grid,
    cv=3,
    scoring='f1_macro',
    n_jobs=-1,
)
grid_search.fit(X_for_search, y_all)
best_rf_params = grid_search.best_params_
print(f"Best Random Forest params: {best_rf_params}\n")


# ==========================================
# STAGE 2: MANUAL OOF (OUT-OF-FOLD) TRAINING — LEAKAGE-SAFE
# ==========================================
print("Step 3: Final 5-Fold OOF training with best hyperparameters...\n")

skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
oof_preds = np.zeros(len(y_all), dtype=int)
oof_proba = np.zeros((len(y_all), 3))
fold_accs, fold_f1s = [], []
stage1_importances = []   # not literal RF importances (KNN has none) — see notes below
stage2_importances = []

for fold, (train_idx, val_idx) in enumerate(skf.split(X, y_all)):
    X_train, X_val = X.iloc[train_idx], X.iloc[val_idx]
    y_train, y_val = y_all.iloc[train_idx], y_all.iloc[val_idx]

    # --- Stage 1: fit ONLY on this fold's training rows ---
    extractor = ILSIExtractor(k=best_k)
    extractor.fit(X_train)                  # y is never passed in — no leakage
    ilsi_train = extractor.transform(X_train)
    ilsi_val = extractor.transform(X_val)   # OOF: val rows never seen during fit

    # --- Stage 2: trained on train fold's (features + OOF-consistent ILSI) ---
    rf = RandomForestClassifier(random_state=RANDOM_STATE, **best_rf_params)
    X_train_aug = np.hstack([X_train.values, ilsi_train])
    X_val_aug = np.hstack([X_val.values, ilsi_val])

    rf.fit(X_train_aug, y_train)
    preds = rf.predict(X_val_aug)
    proba = rf.predict_proba(X_val_aug)

    oof_preds[val_idx] = preds
    oof_proba[val_idx] = proba
    stage2_importances.append(rf.feature_importances_)

    acc = accuracy_score(y_val, preds)
    f1 = f1_score(y_val, preds, average='macro')
    fold_accs.append(acc)
    fold_f1s.append(f1)
    print(f"  Fold {fold + 1}: Accuracy = {acc:.4f} | F1 (macro) = {f1:.4f}")

print(f"\nMean OOF Accuracy: {np.mean(fold_accs):.4f} (+/- {np.std(fold_accs):.4f})")
print(f"Mean OOF F1-macro: {np.mean(fold_fs := fold_f1s):.4f} (+/- {np.std(fold_f1s):.4f})\n")

# ==========================================
# PLOTS: fold-level accuracy/F1, confusion matrix, feature importance
# ==========================================
fig, axes = plt.subplots(1, 2, figsize=(12, 5))
folds_x = list(range(1, 6))
axes[0].plot(folds_x, fold_accs, marker='o', label='Accuracy')
axes[0].plot(folds_x, fold_f1s, marker='s', label='F1 (macro)')
axes[0].set_xlabel('Fold')
axes[0].set_ylabel('Score')
axes[0].set_title('Fold-level Accuracy & F1-score (OOF)')
axes[0].set_xticks(folds_x)
axes[0].legend()
axes[0].grid(alpha=0.3)

cm = confusion_matrix(y_all, oof_preds)
sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
            xticklabels=target_encoder.classes_,
            yticklabels=target_encoder.classes_, ax=axes[1])
axes[1].set_title('Confusion Matrix (OOF Predictions)')
axes[1].set_ylabel('Actual')
axes[1].set_xlabel('Predicted')
plt.tight_layout()
plt.savefig('fold_metrics_and_confusion_matrix.png', dpi=150)
plt.show()
print("Saved plot: fold_metrics_and_confusion_matrix.png")

# Stage 2 feature importance (averaged across folds)
feature_names = list(X.columns) + ['ILSI']
mean_importance = np.mean(stage2_importances, axis=0)
plt.figure(figsize=(8, 5))
order = np.argsort(mean_importance)[::-1]
plt.bar(np.array(feature_names)[order], mean_importance[order])
plt.xticks(rotation=45, ha='right')
plt.title('Stage 2 (Random Forest) Feature Importance')
plt.ylabel('Mean importance across folds')
plt.tight_layout()
plt.savefig('stage2_feature_importance.png', dpi=150)
plt.show()
print("Saved plot: stage2_feature_importance.png")

# Stage 1 "importance": ILSI has no native importances (it's a KNN-based
# index, not a classifier) — instead show correlation of ILSI with each
# raw geological input, which is the honest equivalent for this stage.
final_extractor_probe = ILSIExtractor(k=best_k).fit(X)
ilsi_probe = final_extractor_probe.transform(X).flatten()
geo_corr = {col: np.corrcoef(X[col], ilsi_probe)[0, 1] for col in GEO_COLS}
plt.figure(figsize=(7, 4))
plt.bar(list(geo_corr.keys()), list(geo_corr.values()), color='darkorange')
plt.xticks(rotation=30, ha='right')
plt.title('Stage 1: Correlation of Geological Inputs with ILSI')
plt.ylabel('Pearson correlation')
plt.tight_layout()
plt.savefig('stage1_ilsi_correlation.png', dpi=150)
plt.show()
print("Saved plot: stage1_ilsi_correlation.png\n")

# ==========================================
# FINAL FIT ON FULL DATA + SERIALIZATION
# ==========================================
print("Step 4: Final fit on full dataset for deployment...")
final_extractor = ILSIExtractor(k=best_k).fit(X)
final_ilsi = final_extractor.transform(X)
final_rf = RandomForestClassifier(random_state=RANDOM_STATE, **best_rf_params)
final_rf.fit(np.hstack([X.values, final_ilsi]), y_all)

model_to_save = {
    'extractor': final_extractor,
    'classifier': final_rf,
    'target_encoder': target_encoder,
    'material_encoder': le_material,
    'foundation_encoder': le_foundation,
    'feature_columns': list(X.columns),
    'geo_columns': GEO_COLS,
    'best_k': best_k,
    'best_rf_params': best_rf_params,
}
joblib.dump(model_to_save, 'seismicguard_pipeline.joblib')
print("\nSuccess! Model saved as 'seismicguard_pipeline.joblib'")
print("Target classes (encoder order):", list(target_encoder.classes_))