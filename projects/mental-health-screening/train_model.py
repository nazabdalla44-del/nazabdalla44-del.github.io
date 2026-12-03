"""Re-trains the hybrid (SVM + KNN + Decision Tree) soft-voting model
exactly like mental_health_prediction.ipynb, and saves
hybrid_mental_health_model.joblib next to this file (used by app.py)."""
import os
import joblib
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.svm import SVC
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import VotingClassifier
from sklearn.metrics import accuracy_score, classification_report

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
df = pd.read_csv(os.path.join(BASE_DIR, "mental_health_dataset_final.csv"))

X = df.drop(["User_ID", "Mental_Health_Status", "Primary_Condition"], axis=1)
y = df["Mental_Health_Status"]
categorical = X.select_dtypes(exclude=["number"]).columns
numerical = X.select_dtypes(include=["number"]).columns

preprocessor = ColumnTransformer([
    ("num", StandardScaler(), numerical),
    ("cat", OneHotEncoder(handle_unknown="ignore"), categorical),
])
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y)

def pipe(clf):
    return Pipeline([("preprocessor", preprocessor), ("classifier", clf)])

model = VotingClassifier([
    ("svm", pipe(SVC(kernel="rbf", probability=True, random_state=42))),
    ("knn", pipe(KNeighborsClassifier(n_neighbors=5))),
    ("dt", pipe(DecisionTreeClassifier(random_state=42))),
], voting="soft", weights=[0.4, 0.3, 0.3])
model.fit(X_train, y_train)

pred = model.predict(X_test)
print(f"Test accuracy: {accuracy_score(y_test, pred):.4f}")
print(classification_report(y_test, pred))
joblib.dump(model, os.path.join(BASE_DIR, "hybrid_mental_health_model.joblib"))
print("Saved hybrid_mental_health_model.joblib")
