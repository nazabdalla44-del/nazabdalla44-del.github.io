# 🧠 Brain Tumor MRI Classifier (CNN)

A convolutional neural network that looks at a brain MRI image and classifies it as **meningioma** or **no tumor**, served through a small Flask API.

⚠️ Student research project — not a medical device and not for diagnosis.

![results](training_curves.png)

## How it works
- Images resized to 150×150 RGB and normalized
- Custom CNN trained in Google Colab (`Brain_Tumor_CNN.ipynb`)
- Flask API with `/health` and `/predict` (upload an image under the field name `image`)

## Results
- Accuracy **94.75%** on 800 test images
- Recall **100%** for *no tumor*, precision **100%** for *meningioma*
- See `confusion_matrix.png`, `roc_curve.png`, `training_curves.png`

## Run it
```bash
pip install -r requirements.txt
python app.py
# then POST an image to http://127.0.0.1:5000/predict
```

## Tested ✅
Checked and run in November 2026. Fix: The app looked for a model file that wasn't in the folder; it now finds `brain_tumor_cnn_final.keras` automatically from its own folder.

---
Made by **Naz Diyari** 💖 — [back to portfolio](../../README.md)
