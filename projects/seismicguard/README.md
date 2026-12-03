# 🏚️ SeismicGuard — Post-Earthquake Safety Classifier

A two-stage hybrid ML pipeline that rates a building **Green / Yellow / Red** after an earthquake, with a Streamlit web app.

![results](fold_metrics_and_confusion_matrix.png)

## How it works
- Stage 1 — custom unsupervised **ILSI extractor** (k-nearest neighbours in geological space → Local Seismic Impact Index)
- Stage 2 — **Random Forest** (200 trees, GridSearchCV) on building features + ILSI
- Proper out-of-fold cross-validation, leakage checked, Big-O complexity analysis (`complexity_notes.txt`)
- Full design document in `docs/`

## Results
- Mean 5-fold OOF accuracy **≈ 84%**, macro-F1 ≈ 0.84 on 5,000 records (3 balanced classes)

## Run it
```bash
cd webapp
pip install -r requirements.txt
streamlit run app.py
```

## Tested ✅
Checked and run in November 2026. Fix: Compressed the saved model from 27 MB to 5.6 MB so it fits GitHub's upload limit (predictions unchanged).

---
Made by **Naz Diyari** 💖 — [back to portfolio](../../README.md)
