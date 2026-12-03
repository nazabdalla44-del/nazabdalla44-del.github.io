# 🌸 Hybrid Perfume Recommender

A scent quiz that recommends a perfume using five ML models working together.

## How it works
- **K-Means** groups perfumes into scent clusters
- **KNN** shortlists the 5 closest perfumes to your scent preferences
- **Random Forest + XGBoost** predict your rating for each and re-rank them
- **Decision Tree** gives a second-opinion check
- Flask web app with a card-style quiz

## Results
- Trained on a 5,000-row synthetic dataset (600-perfume inventory)

## Run it
```bash
pip install -r requirements.txt
python app.py
# open http://127.0.0.1:5000
```

## Tested ✅
Checked and run in November 2026. Fix: The web page file was empty, so I rebuilt the quiz page. The app now loads the version-safe `_fixed` model (XGBoost stored as JSON) so it works on new XGBoost versions.

---
Made by **Naz Diyari** 💖 — [back to portfolio](../../README.md)
