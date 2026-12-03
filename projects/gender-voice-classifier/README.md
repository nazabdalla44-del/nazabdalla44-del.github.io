# 🎙️ Gender Recognition from Voice

Upload a `.wav` voice clip and the model predicts **male / female** with a confidence score — through a drag-and-drop web page.

## How it works
- 34 acoustic features with librosa: pitch (YIN f0), spectral centroid/bandwidth/rolloff, zero-crossing rate, RMS, 13 MFCCs (mean + std)
- Soft-voting ensemble: **SVM (RBF) + Random Forest**, weights 2:1, tuned with grid search
- Flask backend + HTML/JS drag-and-drop interface

## Results
- Test accuracy **100%**, 5-fold CV **99.88% ± 0.15%**, ROC-AUC 1.00 on 2,000 clips

## Run it
```bash
pip install -r requirements.txt
python app.py
# open http://127.0.0.1:5000
```

## Tested ✅
Checked and run in November 2026.

---
Made by **Naz Diyari** 💖 — [back to portfolio](../../README.md)
