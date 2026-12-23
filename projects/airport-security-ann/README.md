# 🛫 AI Airport Security Assistant (ANN)

An artificial neural network that suggests a passenger screening level — **Normal**, **Secondary** or **High-Risk** — from 14 travel features, with a web UI, prediction history and PDF reports.

![results](model_comparison.png)

## How it works
- Synthetic dataset of 5,000 passengers, 14 features (bags, weights, electronics, liquids, alerts, class, ticket type…)
- Compared several ANN sizes; best: 64 → 32 → 16 → 3 with dropout, Adam optimizer
- Flask app with explanation of the top features, SQLite history page and one-click PDF report (fpdf2)

## Results
- Test accuracy **84.7%**, F1 **0.847**
- Charts: `model_comparison.png`, `confusion_matrix.png`, `training_history.png`

## Run it
```bash
pip install -r requirements.txt
python app.py
# open http://localhost:5000
```

## Tested ✅
Checked and run in November 2026. Fix: The app now always runs from its own folder, so the model files are found even when started from VS Code or another directory.

---
Made by **Naz Diyari** 💖 — [back to portfolio](../../README.md)

## Live demo (new)
`live/` runs this exact trained network in the browser: the Keras weights, label encoders and scaler are exported to `model.json`. On the same 1,000 test passengers the browser version gets the same 84.7% accuracy. Change any field and the decision updates live, with a "what would change the decision" explanation.
