# ✍️ MNIST Handwritten Digit Recognizer

Draw a digit and a neural network guesses it — as a Flask web app *and* a desktop tkinter app with a live neural-network visualization.

## How it works
- Model trained in Colab on MNIST (Keras)
- Smart preprocessing like the original MNIST: crop, resize to 20×20, centre by mass in a 28×28 box
- Returns the digit plus confidence for all 10 classes

## Results
- Web app tested end-to-end ✅

## Run it
```bash
pip install -r requirements.txt
python app.py          # web version
python tkinter_app.py  # desktop version
```

## Tested ✅
Checked and run in November 2026.

---
Made by **Naz Diyari** 💖 — [back to portfolio](../../README.md)

## Live demo (new)
`live/` runs my trained network in plain JavaScript (no library): the Keras weights are exported to `weights.bin`, the drawing goes through the same preprocessing as `preprocessing.py`, and you can watch the 128 hidden neurons light up while you draw. The JavaScript outputs match the Keras model exactly.
