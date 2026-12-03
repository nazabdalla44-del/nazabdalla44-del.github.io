import streamlit as st
import joblib
import numpy as np
import pandas as pd

# IMPORTANT: this import must exist even though ILSIExtractor isn't
# called by name below. joblib needs this exact class importable
# from this exact module path to unpickle the saved model.
from pipeline_classes import ILSIExtractor

st.set_page_config(page_title="SeismicGuard", page_icon="🏚️")
st.title("🏚️ SeismicGuard — Post-Earthquake Safety Classifier")

@st.cache_resource
def load_model():
    return joblib.load("seismicguard_pipeline.joblib")

model = load_model()
extractor = model['extractor']
clf = model['classifier']
target_encoder = model['target_encoder']
material_encoder = model['material_encoder']
foundation_encoder = model['foundation_encoder']
feature_columns = model['feature_columns']

st.subheader("Building Parameters")
col1, col2 = st.columns(2)

with col1:
    distance_epicenter = st.number_input("Distance from epicenter (km)", 0.0, 500.0, 50.0)
    peak_ground_acceleration = st.number_input("Peak ground acceleration (g)", 0.0, 3.0, 0.5)
    soil_liquefaction_index = st.slider("Soil liquefaction index", 0.0, 1.0, 0.3)
    seismic_wave_frequency = st.number_input("Seismic wave frequency (Hz)", 0.0, 20.0, 3.0)

with col2:
    age_of_building = st.number_input("Age of building (years)", 0, 200, 20)
    construction_material = st.selectbox("Construction material", material_encoder.classes_)
    foundation_type = st.selectbox("Foundation type", foundation_encoder.classes_)
    number_of_floors = st.number_input("Number of floors", 1, 50, 3)
    structural_irregularity_flag = st.selectbox("Structural irregularity?", [0, 1])

if st.button("Predict Safety Tier", type="primary"):
    try:
        row = pd.DataFrame([{
            'distance_epicenter': distance_epicenter,
            'peak_ground_acceleration': peak_ground_acceleration,
            'soil_liquefaction_index': soil_liquefaction_index,
            'seismic_wave_frequency': seismic_wave_frequency,
            'age_of_building': age_of_building,
            'construction_material': material_encoder.transform([construction_material])[0],
            'foundation_type': foundation_encoder.transform([foundation_type])[0],
            'number_of_floors': number_of_floors,
            'structural_irregularity_flag': structural_irregularity_flag,
        }])[feature_columns]

        ilsi = extractor.transform(row)
        X_aug = np.hstack([row.values, ilsi])
        pred_idx = clf.predict(X_aug)[0]
        proba = clf.predict_proba(X_aug)[0]
        label = target_encoder.inverse_transform([pred_idx])[0]
        confidence = proba[pred_idx]

        colors = {"Green": "🟢", "Yellow": "🟡", "Red": "🔴"}
        st.markdown(f"## {colors.get(label,'')} Safety Tier: **{label}**")
        st.metric("Confidence", f"{confidence*100:.1f}%")

        st.write("Class probabilities:")
        for cls, p in zip(target_encoder.classes_, proba):
            st.write(f"{colors.get(cls,'')} {cls}: {p*100:.1f}%")

    except Exception as e:
        st.error(f"Prediction failed: {e}")