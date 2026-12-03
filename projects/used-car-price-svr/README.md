# 🚗 AutoSense AI — Used Car Price Estimator

A chat-style desktop app that estimates a used car's price from its age, mileage, engine size, brand and fuel type.

## How it works
- **Support Vector Regression** (non-linear kernel)
- Normalization + standardization pipeline, scaled target
- Custom dark-theme tkinter chat interface

## Results
- MAE ≈ $7,006, RMSE ≈ $8,779, R² = 0.51

## Run it
```bash
pip install -r requirements.txt
python used_car_price_chatbot.py
```

## Tested ✅
Checked and run in November 2026. Fix: Two encoder files the app needs were saved in a different folder; they're now next to the app.

---
Made by **Naz Diyari** 💖 — [back to portfolio](../../README.md)
