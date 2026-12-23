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

## Live demo (new)
`live/` runs the trained Random Forest (all 300 trees, 64,290 nodes packed into `forest.bin`, about 1 MB) in the browser. "Find my laptop" ranks all 1,500 laptops by how sure the forest is about the use you pick, within your budget, weight and OS. "Build a laptop" shows the forest's vote live as you change the specs. The browser picks the same top class as Python for all 1,500 laptops.
