import io
import os

import numpy as np
from flask import Flask, jsonify, request
from PIL import Image
from tensorflow.keras.models import load_model

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# Use the best checkpoint if it's there, otherwise the final .keras model
MODEL_PATH = next(
    (os.path.join(BASE_DIR, f) for f in ("best_brain_tumor_cnn.h5", "brain_tumor_cnn_final.keras")
     if os.path.exists(os.path.join(BASE_DIR, f))),
    os.path.join(BASE_DIR, "brain_tumor_cnn_final.keras"),
)
IMG_SIZE = (150, 150)

app = Flask(__name__)
model = load_model(MODEL_PATH)


def preprocess_image(file_stream):
    img = Image.open(file_stream).convert("RGB")
    img = img.resize(IMG_SIZE)
    arr = np.asarray(img, dtype=np.float32) / 255.0
    arr = np.expand_dims(arr, axis=0)
    return arr


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "model_loaded": model is not None})


@app.route("/predict", methods=["POST"])
def predict():
    if "image" not in request.files:
        return jsonify({"error": "No file provided under field name 'image'"}), 400

    file = request.files["image"]

    if file.filename == "":
        return jsonify({"error": "No file selected"}), 400

    try:
        arr = preprocess_image(file.stream)
    except Exception:
        return jsonify({"error": "Invalid or unreadable image file"}), 400

    raw = float(model.predict(arr, verbose=0)[0][0])

    if raw > 0.5:
        predicted_class = "no tumor"
        confidence = raw
    else:
        predicted_class = "meningioma"
        confidence = 1 - raw

    return jsonify({"predicted_class": predicted_class, "confidence": confidence})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
