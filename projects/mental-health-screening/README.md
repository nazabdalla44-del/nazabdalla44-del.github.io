# 💬 Mental Health Screening Chatbot

A chat-style web app that asks wellbeing questions (including the standard PHQ-9 and GAD-7 questionnaires) and predicts a status: Normal, Mild, Moderate or Severe.

⚠️ Educational demo on synthetic data — not a diagnostic tool.

## How it works
- Hybrid **soft-voting** model: SVM + KNN + Decision Tree (weights 0.4 / 0.3 / 0.3)
- ColumnTransformer: StandardScaler for numbers + One-Hot for categories
- Flask backend + conversational HTML front end

## Results
- Test accuracy **99%** on a synthetic dataset of 3,000 users

## Run it
```bash
pip install -r requirements.txt
python train_model.py   # creates the model (already included)
python app.py
```

## Tested ✅
Checked and run in November 2026. Fix: The saved model file belonged to a different dataset, so every prediction failed. I added `train_model.py` (same pipeline as the notebook) and retrained the correct model.

---
Made by **Naz Diyari** 💖 — [back to portfolio](../../README.md)
