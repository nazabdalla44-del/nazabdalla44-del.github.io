# 🎬 Movie Recommender Chatbot (TMDB)

A desktop chatbot that recommends movies from the TMDB dataset using a deep-learning genre model.

## How it works
- Keras model trained in Colab on the TMDB Kaggle dataset
- Multi-label genre prediction + similarity ranking
- Threaded tkinter chat UI with chat bubbles

## Results
- Model files are large and are kept outside this repo

## Run it
```bash
pip install -r requirements.txt
# put the tmdb_chatbot_artifacts folder next to movie_app.py
python movie_app.py
```

## Tested ✅
Checked and run in November 2026. Fix: The model folder path was hard-coded to one computer; it now looks next to the script.

---
Made by **Naz Diyari** 💖 — [back to portfolio](../../README.md)
