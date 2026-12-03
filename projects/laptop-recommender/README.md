# 💻 Laptop Recommender Chatbot

A desktop chatbot (tkinter) that asks about the laptop you want and tells you which category fits you: Gaming, Business, Creative Professional, Budget or Ultra-Portable/Student.

## How it works
- Pipeline: One-Hot encoding + **Random Forest** (300 trees)
- 12 questions: brand, CPU, RAM, storage, GPU, screen, resolution, weight, battery, OS, budget

## Results
- Model tested on example answers ✅

## Run it
```bash
pip install -r requirements.txt
python laptop_recommender_chatbot.py
# click 'Load Model' and pick laptop_model.joblib
```

## Tested ✅
Checked and run in November 2026.

---
Made by **Naz Diyari** 💖 — [back to portfolio](../../README.md)
