import base64
import os
import tempfile

import numpy as np
from flask import Flask, jsonify, render_template, request
from tensorflow import keras

from preprocessing import prepare_drawing

app = Flask(__name__)
MODEL_PATH = os.path.join(os.path.dirname(__file__), "mnist_model.keras")
model = None


def load_model():
    global model
    if model is None:
        model = keras.models.load_model(MODEL_PATH)
    return model


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/predict", methods=["POST"])
def predict():
    payload = request.get_json(silent=True) or {}
    image_data = payload.get("image", "")
    if not image_data:
        return jsonify({"error": "No image provided"}), 400

    if "," in image_data:
        header, encoded = image_data.split(",", 1)
        if "base64" not in header:
            return jsonify({"error": "Unsupported image format"}), 400
    else:
        encoded = image_data

    try:
        image_bytes = base64.b64decode(encoded)
    except Exception:
        return jsonify({"error": "Invalid base64 image"}), 400

    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp_file:
        tmp_file.write(image_bytes)
        tmp_path = tmp_file.name

    try:
        input_tensor = prepare_drawing(tmp_path)
        predictions = load_model().predict(input_tensor, verbose=0)[0]
        predictions = np.array(predictions, dtype=float)
        predicted_index = int(np.argmax(predictions))
        confidences = [
            {"digit": idx, "confidence": round(float(prob * 100), 2)}
            for idx, prob in enumerate(predictions)
        ]
        return jsonify(
            {
                "predicted_digit": predicted_index,
                "confidence": round(float(predictions[predicted_index] * 100), 2),
                "confidences": confidences,
            }
        )
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
