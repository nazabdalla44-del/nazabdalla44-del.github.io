"""
Gender Voice Recognition — Flask Backend
=========================================

Loads the trained artifacts produced by the Colab notebook:
    - final_voting_model.pkl   (SVM + Random Forest soft-voting ensemble)
    - scaler.pkl               (StandardScaler fitted on training features)
    - label_encoder.pkl        (maps 0/1 <-> 'female'/'male')

Serves a simple web GUI (templates/index.html) where a user uploads a .wav
file and gets back a Male/Female prediction with a confidence score.

Run with:
    python app.py
Then open:
    http://127.0.0.1:5000
"""

import os
import uuid
import traceback

import numpy as np
import librosa
import joblib

from flask import Flask, request, render_template, jsonify

# --------------------------------------------------------------------------
# Configuration
# --------------------------------------------------------------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Put your three .pkl files in the same folder as this script,
# or change MODELS_DIR to point wherever you saved them.
MODELS_DIR = BASE_DIR

MODEL_PATH = os.path.join(MODELS_DIR, "final_voting_model.pkl")
SCALER_PATH = os.path.join(MODELS_DIR, "scaler.pkl")
ENCODER_PATH = os.path.join(MODELS_DIR, "label_encoder.pkl")

UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

ALLOWED_EXTENSIONS = {".wav"}
SAMPLE_RATE = 16000
F0_MIN, F0_MAX = 50, 500

# This order MUST match the column order used during training in the
# notebook (base features first, then interleaved MFCC mean/std pairs).
FEATURE_COLUMNS = (
    ["duration", "mean_f0", "std_f0",
     "spectral_centroid_mean", "spectral_bandwidth_mean",
     "spectral_rolloff_mean", "zcr_mean", "rms_mean"]
    + [f"mfcc_{i}_{stat}" for i in range(1, 14) for stat in ("mean", "std")]
)

# --------------------------------------------------------------------------
# Load model artifacts once, at startup
# --------------------------------------------------------------------------

app = Flask(__name__)

model = None
scaler = None
label_encoder = None
load_error = None

try:
    model = joblib.load(MODEL_PATH)
    scaler = joblib.load(SCALER_PATH)
    label_encoder = joblib.load(ENCODER_PATH)
    print("✅ Model, scaler, and label encoder loaded successfully.")
except Exception as e:
    # We don't crash the app on startup — instead we show a clear error
    # in the GUI so the user knows to place the .pkl files correctly.
    load_error = str(e)
    print(f"⚠️  Could not load model artifacts: {load_error}")
    print(f"    Expected files in: {MODELS_DIR}")
    print(f"    - {MODEL_PATH}")
    print(f"    - {SCALER_PATH}")
    print(f"    - {ENCODER_PATH}")


# --------------------------------------------------------------------------
# Feature extraction — identical logic to the training notebook
# --------------------------------------------------------------------------

def extract_features(file_path):
    """Extract the same 34 acoustic features used during training."""
    y, sr = librosa.load(file_path, sr=SAMPLE_RATE)

    if y is None or len(y) == 0:
        raise ValueError("The audio file appears to be empty or unreadable.")

    duration = librosa.get_duration(y=y, sr=sr)

    f0 = librosa.yin(y, fmin=F0_MIN, fmax=F0_MAX, sr=sr)
    f0 = f0[np.isfinite(f0)]
    mean_f0 = float(np.mean(f0)) if len(f0) > 0 else 0.0
    std_f0 = float(np.std(f0)) if len(f0) > 0 else 0.0

    spectral_centroid = librosa.feature.spectral_centroid(y=y, sr=sr)[0]
    spectral_bandwidth = librosa.feature.spectral_bandwidth(y=y, sr=sr)[0]
    spectral_rolloff = librosa.feature.spectral_rolloff(y=y, sr=sr)[0]
    zcr = librosa.feature.zero_crossing_rate(y)[0]
    rms = librosa.feature.rms(y=y)[0]
    mfccs = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)

    features = {
        "duration": duration,
        "mean_f0": mean_f0,
        "std_f0": std_f0,
        "spectral_centroid_mean": float(np.mean(spectral_centroid)),
        "spectral_bandwidth_mean": float(np.mean(spectral_bandwidth)),
        "spectral_rolloff_mean": float(np.mean(spectral_rolloff)),
        "zcr_mean": float(np.mean(zcr)),
        "rms_mean": float(np.mean(rms)),
    }
    for i in range(13):
        features[f"mfcc_{i+1}_mean"] = float(np.mean(mfccs[i]))
        features[f"mfcc_{i+1}_std"] = float(np.std(mfccs[i]))

    # Build the feature vector in the exact column order used at training time.
    vector = np.array([[features[col] for col in FEATURE_COLUMNS]])
    return vector


# --------------------------------------------------------------------------
# Routes
# --------------------------------------------------------------------------

@app.route("/")
def home():
    return render_template("index.html", load_error=load_error)


@app.route("/predict", methods=["POST"])
def predict():
    if load_error:
        return jsonify({
            "success": False,
            "error": f"Model artifacts failed to load: {load_error}"
        }), 500

    if "audio_file" not in request.files:
        return jsonify({"success": False, "error": "No file was uploaded."}), 400

    file = request.files["audio_file"]

    if file.filename == "":
        return jsonify({"success": False, "error": "No file was selected."}), 400

    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        return jsonify({
            "success": False,
            "error": f"Unsupported file type '{ext}'. Please upload a .wav file."
        }), 400

    # Save to a unique temp path so concurrent uploads don't collide.
    temp_filename = f"{uuid.uuid4().hex}{ext}"
    temp_path = os.path.join(UPLOAD_DIR, temp_filename)

    try:
        file.save(temp_path)

        features = extract_features(temp_path)
        features_scaled = scaler.transform(features)

        prediction = model.predict(features_scaled)[0]
        probabilities = model.predict_proba(features_scaled)[0]

        predicted_label = label_encoder.inverse_transform([prediction])[0]
        confidence = float(np.max(probabilities)) * 100

        # Build a full probability breakdown, e.g. {"female": 82.3, "male": 17.7}
        prob_breakdown = {
            label_encoder.classes_[i]: round(float(probabilities[i]) * 100, 2)
            for i in range(len(label_encoder.classes_))
        }

        return jsonify({
            "success": True,
            "prediction": predicted_label,
            "confidence": round(confidence, 2),
            "probabilities": prob_breakdown,
        })

    except Exception as e:
        traceback.print_exc()
        return jsonify({
            "success": False,
            "error": f"Could not process this audio file: {e}"
        }), 500

    finally:
        # Always clean up the temp file, even if something failed above.
        if os.path.exists(temp_path):
            os.remove(temp_path)


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
