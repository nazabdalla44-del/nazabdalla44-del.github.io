from flask import Flask, render_template, request
import pickle
import numpy as np
import pandas as pd
import os

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def load_bundle():
    """Load the hybrid model bundle.

    Prefers the *_fixed.pkl file, which stores XGBoost as JSON so it loads on
    any XGBoost version, and rebuilds the XGBoost regressor from that JSON.
    Falls back to the original pickle if the fixed file is missing.
    """
    fixed_path = os.path.join(BASE_DIR, "final_perfume_hybrid_model_fixed.pkl")
    old_path = os.path.join(BASE_DIR, "final_perfume_hybrid_model.pkl")
    if os.path.exists(fixed_path):
        with open(fixed_path, "rb") as f:
            bundle = pickle.load(f)
        import xgboost as xgb
        params = {k: v for k, v in bundle["xgboost_params"].items() if v is not None}
        reg = xgb.XGBRegressor(**params)
        booster = xgb.Booster()
        booster.load_model(bytearray(bundle["xgboost_booster_json"], "utf-8"))
        reg._Booster = booster
        bundle["xgboost_model"] = reg
        return bundle
    with open(old_path, "rb") as f:
        return pickle.load(f)


try:
    model_components = load_bundle()
    print("Model components successfully loaded!")
except Exception as e:
    print(f"Error loading pickle file: {e}")
    model_components = None

# Column order the scaler / RF / XGBoost were trained on (must match exactly)
FEATURE_ORDER = [
    'user_age_group', 'user_gender', 'preferred_intensity',
    'pref_floral', 'pref_woody', 'pref_fresh', 'pref_spicy',
    'pref_sweet', 'pref_citrus', 'pref_musky', 'pref_green',
    'brand', 'main_accord', 'longevity_hours', 'sillage', 'price_tier',
    'cluster_label', 'perfume_floral', 'perfume_woody', 'perfume_fresh',
    'perfume_spicy', 'perfume_sweet', 'perfume_citrus', 'perfume_musky',
    'perfume_green'
]

SCENT_KEYS = ["floral", "woody", "fresh", "spicy", "sweet", "citrus", "musky", "green"]


@app.route('/')
def home():
    return render_template('index.html')


@app.route('/predict', methods=['POST'])
def predict():
    if not model_components:
        return render_template('index.html', prediction_text="Error: Model is not available.")

    try:
        encoders = model_components['categorical_encoders']
        knn_model = model_components['knn_model']
        rf_model = model_components['random_forest_model']
        xgb_model = model_components['xgboost_model']
        dt_model = model_components['decision_tree_model']
        scaler = model_components['input_scaler']
        inventory = model_components['perfume_inventory_db']

        # 1. Read quiz answers from the form
        user_age = request.form.get('age_group')
        user_gender = request.form.get('gender')
        user_intensity = request.form.get('intensity')
        pref_scores = {k: float(request.form.get(f'pref_{k}', 0)) for k in SCENT_KEYS}

        # 2. KNN — find nearest perfumes using the 8 scent-preference scores
        knn_query = np.array([[pref_scores[k] for k in SCENT_KEYS]])
        distances, indices = knn_model.kneighbors(knn_query, n_neighbors=5)
        shortlist = inventory.iloc[indices[0]].copy()

        # 3. Build the full 25-feature row for each shortlisted perfume so
        #    Random Forest / XGBoost can re-rank by predicted rating
        encoded_age = encoders['user_age_group'].transform([user_age])[0]
        encoded_gender = encoders['user_gender'].transform([user_gender])[0]
        encoded_intensity = encoders['preferred_intensity'].transform([user_intensity])[0]

        rows = []
        for _, perfume in shortlist.iterrows():
            encoded_brand = encoders['brand'].transform([perfume['brand']])[0]
            encoded_accord = encoders['main_accord'].transform([perfume['main_accord']])[0]
            encoded_price = encoders['price_tier'].transform([perfume['price_tier']])[0]

            row = {
                'user_age_group': encoded_age,
                'user_gender': encoded_gender,
                'preferred_intensity': encoded_intensity,
                'pref_floral': pref_scores['floral'],
                'pref_woody': pref_scores['woody'],
                'pref_fresh': pref_scores['fresh'],
                'pref_spicy': pref_scores['spicy'],
                'pref_sweet': pref_scores['sweet'],
                'pref_citrus': pref_scores['citrus'],
                'pref_musky': pref_scores['musky'],
                'pref_green': pref_scores['green'],
                'brand': encoded_brand,
                'main_accord': encoded_accord,
                'longevity_hours': perfume['longevity_hours'],
                'sillage': perfume['sillage'],
                'price_tier': encoded_price,
                'cluster_label': perfume['cluster_label'],
                'perfume_floral': perfume['perfume_floral'],
                'perfume_woody': perfume['perfume_woody'],
                'perfume_fresh': perfume['perfume_fresh'],
                'perfume_spicy': perfume['perfume_spicy'],
                'perfume_sweet': perfume['perfume_sweet'],
                'perfume_citrus': perfume['perfume_citrus'],
                'perfume_musky': perfume['perfume_musky'],
                'perfume_green': perfume['perfume_green'],
            }
            rows.append(row)

        X = pd.DataFrame(rows, columns=FEATURE_ORDER)
        X_scaled = scaler.transform(X)

        # 4. Re-rank shortlist with Random Forest and XGBoost predicted ratings
        X_scaled = pd.DataFrame(X_scaled, columns=FEATURE_ORDER)
        rf_preds = rf_model.predict(X_scaled)
        xgb_preds = xgb_model.predict(X_scaled)
        shortlist['rf_score'] = rf_preds
        shortlist['xgb_score'] = xgb_preds
        shortlist['combined_score'] = (rf_preds + xgb_preds) / 2

        best_idx = shortlist['combined_score'].idxmax()
        best_row_pos = shortlist.index.get_loc(best_idx)
        top_pick = shortlist.loc[best_idx]

        # 5. Decision Tree explanation for the top pick
        dt_pred = dt_model.predict(X.iloc[[best_row_pos]])[0]

        result_message = (
            f"Try \"{top_pick['perfume_name']}\" by {top_pick['brand']} "
            f"({top_pick['main_accord']} accord). "
            f"Predicted rating: {shortlist.loc[best_idx, 'combined_score']:.1f}/5 "
            f"(Random Forest: {shortlist.loc[best_idx, 'rf_score']:.1f}, "
            f"XGBoost: {shortlist.loc[best_idx, 'xgb_score']:.1f}, "
            f"Decision Tree check: {dt_pred:.1f}). "
            f"Longevity ~{top_pick['longevity_hours']}h, sillage {top_pick['sillage']}/5."
        )

    except Exception as e:
        result_message = f"Error performing prediction: {str(e)}"

    return render_template('index.html', prediction_text=result_message)


if __name__ == '__main__':
    app.run(debug=True, port=5000)