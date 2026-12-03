# 🛫 How to Use the Jupyter Notebook in Google Colab
## Complete Step-by-Step Instructions

---

## What You Have

✅ **Airport_Security_ANN_Complete.ipynb**
- Production-ready Jupyter notebook for Google Colab
- Includes data upload, training, evaluation, and downloads
- Trains 3 model variants and selects the best one
- Generates all files needed for submission

✅ **airport_security_dataset.csv**
- 5,000 synthetic passenger records
- 14 input features + 1 target
- Ready to use with the notebook

✅ **app.py**
- Flask web app (for after training)
- Loads the trained model
- Creates interactive web interface

---

## PHASE 1: UPLOAD & TRAIN IN COLAB (5-10 minutes)

### Step 1: Open Google Colab

1. Go to: **https://colab.research.google.com**
2. You should see: **Google Colaboratory** homepage
3. Click: **"+ New notebook"** (or File → New Notebook)

### Step 2: Copy the Notebook Code

1. **Find the file:** `Airport_Security_ANN_Complete.ipynb`
   - This is a `.ipynb` file (Jupyter notebook format)
   - Already formatted for Colab

2. **Option A: Upload .ipynb directly**
   - In Colab: File → Upload notebook
   - Select: `Airport_Security_ANN_Complete.ipynb`
   - Colab loads entire notebook ✓

3. **Option B: Copy cells manually**
   - Open `.ipynb` file in text editor
   - Copy the Python code from "cell_type": "code" sections
   - Paste into Colab cells

**We recommend Option A** (faster and easier)

### Step 3: Have Your Dataset Ready

Before running the notebook, make sure you have:
- ✅ `airport_security_dataset.csv` (downloaded/available)
- ✅ Your Google Colab notebook open and ready

### Step 4: Run Cell 1 - Imports & Setup

```
Click: ▶ (Play button) on Cell 1
```

**What happens:**
```
Output:
  ✓ Google Colab environment detected
  ✓ All imports successful!
```

**Wait for:** Green checkmark ✓

### Step 5: Run Cell 2 - Upload Dataset

```
Click: ▶ (Play button) on Cell 2
```

**What happens:**
```
Output:
  📁 Click 'Choose Files' below and select your CSV file:
```

**When you see this:**
1. Click "Choose Files" button
2. Navigate to and select: `airport_security_dataset.csv`
3. Wait for upload to complete

**Expected output:**
```
✓ File uploaded: airport_security_dataset.csv
✓ Shape: 5,000 rows × 15 columns
```

### Step 6: Run Cells 3-11 (Training) - Auto-Sequential

These cells must run in order (3 → 4 → 5 → 6 → 7 → 8 → 9 → 10 → 11).

**Option A: Run individually**
```
Click each ▶ button from Cell 3 → Cell 11
Wait for each to complete before clicking next
```

**Option B: Run all at once** (Faster)
```
Menu: Runtime → Run all
Colab runs all cells automatically
Wait for completion (~3-5 minutes)
```

**TIMING:**
- Cell 1-6: ~30 seconds (data loading & prep)
- Cell 7: ~10 seconds (build models)
- Cell 8: ~2-3 minutes ⏳ (TRAINING - patience!)
- Cell 9-10: ~30 seconds (evaluation)
- Cell 11: ~10 seconds (saving files)
- **TOTAL: 3-5 minutes**

### Step 7: Monitor Progress

**What each cell does:**

| Cell | What | Output | Time |
|------|------|--------|------|
| 1 | Import libraries | ✓ All imports successful | 5 sec |
| 2 | Load CSV | Shape: 5,000 × 15 | 5 sec |
| 3 | Explore data | Class distribution charts | 5 sec |
| 4 | Split data | Train: 3,000, Val: 1,000, Test: 1,000 | 2 sec |
| 5 | Encode features | ✓ All features encoded | 2 sec |
| 6 | Scale features | Mean≈0, Std≈1 | 2 sec |
| 7 | Build 3 models | ✓ 3 variants ready | 10 sec |
| 8 | **TRAIN MODELS** | 🔄 Training... (50 epochs × 3) | 2-3 min |
| 9 | **Evaluate** | Accuracy: 84.9% | 30 sec |
| 10 | **Save** | ✓ All files saved | 10 sec |
| 11 | **Download** | 📥 ZIP ready | Auto-download |

### Step 8: Download the ZIP File

**When you see:**
```
READY TO DOWNLOAD!
📥 Click the download link below:
```

1. Look for download button/link in Cell 12 output
2. Click to download: **`airport_security_model_COMPLETE.zip`**
3. File will appear in your Downloads folder
4. Wait for ~50 KB file to download

**What's in the ZIP:**
```
airport_security_model_COMPLETE.zip/
├── airport_security_ann.h5 (trained model)
├── label_encoders.pkl (feature encoding)
├── y_encoder.pkl (class encoding)
├── scaler.pkl (feature scaling)
├── confusion_matrix.png (evaluation chart)
├── training_history.png (loss/accuracy curves)
├── class_distribution.png (class breakdown)
├── model_comparison.png (3 variants comparison)
└── EVALUATION_SUMMARY.txt (results summary)
```

---

## PHASE 2: RUN THE WEB APP (5 minutes)

### Step 1: Unzip the Downloaded File

1. Find in Downloads: `airport_security_model_COMPLETE.zip`
2. Right-click → Extract All (Windows) or Extract (Mac)
3. New folder created with all model files

### Step 2: Add Flask App

1. Find the file: `app.py`
2. Copy it
3. Paste into the SAME folder where you unzipped (with the .h5 and .pkl files)

**Your folder should now have:**
```
✓ airport_security_ann.h5
✓ label_encoders.pkl
✓ y_encoder.pkl
✓ scaler.pkl
✓ app.py              ← Just added this
✓ confusion_matrix.png
✓ training_history.png
✓ class_distribution.png
✓ model_comparison.png
✓ EVALUATION_SUMMARY.txt
```

### Step 3: Open Command Prompt/Terminal

**Windows:**
1. Press: **Win + R**
2. Type: **cmd**
3. Press: **Enter**

**Mac:**
1. Press: **Cmd + Space**
2. Type: **terminal**
3. Press: **Enter**

**Linux:**
1. Press: **Ctrl + Alt + T**

### Step 4: Navigate to Your Folder

In terminal, type:
```bash
cd Downloads
cd [folder_name]  # Replace with your folder name
```

Or copy the full path:
```bash
cd "C:\Users\YourName\Downloads\airport_model_files"
```

### Step 5: Install Requirements (One-time)

```bash
pip install flask tensorflow numpy pandas scikit-learn
```

**Wait for:** "Successfully installed..."

### Step 6: Run the App

```bash
python app.py
```

**You should see:**
```
FLASK APP STARTING...
✓ Loaded model: airport_security_ann.h5
✓ Loaded encoders: label_encoders.pkl
✓ Loaded label encoder: y_encoder.pkl
✓ Loaded scaler: scaler.pkl

Open your browser and go to: http://localhost:5000
(Press Ctrl+C to stop the server)
```

### Step 7: Open in Browser

1. Open Firefox, Chrome, Safari, or Edge
2. Type in address bar: **http://localhost:5000**
3. Press Enter
4. See the beautiful airport security prediction interface!

### Step 8: Make Predictions

**Fill in passenger info:**
- Age: 35
- Gender: Male
- Flight Type: International
- Number of Bags: 2
- Carry-on Weight: 5.5 kg
- Checked Bag Weight: 20.0 kg
- Total Bag Weight: (auto-calculated)
- Number of Electronics: 1
- Number of Liquids: 0
- Power Bank: No
- Previous Travel History: 5
- Security Alert: No
- Travel Class: Economy
- Ticket Type: One-way

**Click:** 🔍 Predict Inspection Level

**See results:**
```
🟢 NORMAL INSPECTION
92% Confidence

All Probabilities:
High-Risk: 5%
Normal: 92%
Secondary: 3%
```

### Step 9: Stop the App

In terminal:
```bash
Press: Ctrl + C
```

App stops, you can run `python app.py` again anytime.

---

## COMPLETE FILE CHECKLIST

### For Your Submission

**From Colab Training:**
- ✅ `Airport_Security_ANN_Complete.ipynb` (the notebook itself)
- ✅ `airport_security_ann.h5` (trained model from ZIP)
- ✅ `airport_security_dataset.csv` (input data)
- ✅ `confusion_matrix.png` (from ZIP)
- ✅ `training_history.png` (from ZIP)
- ✅ `class_distribution.png` (from ZIP)
- ✅ `model_comparison.png` (from ZIP)
- ✅ `EVALUATION_SUMMARY.txt` (from ZIP)

**Code Files:**
- ✅ `app.py` (Flask web app)
- ✅ Source code (included in notebook)

**Documentation:**
- ✅ `TECHNICAL_REPORT_TEMPLATE.md` (fill in your results)
- ✅ `DATASET_DOCUMENTATION.md` (explains the data)
- ✅ `HOW_TO_USE_NOTEBOOK.md` (this file)

**Presentation:**
- ❌ `Presentation.pptx` (you create this - 5-10 slides)

---

## TROUBLESHOOTING

### Problem: "airport_security_dataset.csv not found"

**Solution:**
1. Make sure file is downloaded
2. In Colab Cell 2, click "Choose Files"
3. Select the CSV file again
4. Re-run Cell 2

### Problem: "Model takes forever to train"

**Normal!** Training 3 models for 50 epochs takes 2-3 minutes.
- Cell 8 will show: `Epoch 1/50`, `Epoch 2/50`, etc.
- This is expected - neural networks are slow
- Get a coffee ☕ and wait

### Problem: "Module not found" or "No module named 'flask'"

**Solution:**
```bash
pip install flask tensorflow numpy pandas scikit-learn
```

Wait for "Successfully installed..." message.

### Problem: "Address already in use" (Flask)

**Solution:**
```bash
1. In terminal: Press Ctrl + C
2. Wait 5 seconds
3. Type: python app.py
```

Or use different port:
```bash
# In app.py, change last line from:
app.run(debug=True, port=5000)
# To:
app.run(debug=True, port=5001)
```

### Problem: "Browser shows connection refused"

**Solution:**
1. Make sure you typed: http://localhost:5000 (not https://)
2. Make sure terminal still shows: "FLASK APP STARTING..."
3. Wait a few seconds after running app
4. Refresh browser (Ctrl + R)

### Problem: "What if I run the notebook twice?"

**No problem!**
- Running twice just retrains the model
- Results might be slightly different (randomness in ANN)
- Just download the new ZIP

### Problem: "Can I modify the notebook?"

**Yes!** Feel free to:
- Change number of epochs (Cell 8)
- Add more features
- Try different architectures
- Experiment! (that's the learning part)

---

## TIPS & TRICKS

### Notebook Tips

1. **Run all at once:** Runtime → Run all
2. **Clear output:** Edit → Clear all outputs (before submission)
3. **Save notebook:** File → Save (Ctrl + S)
4. **Download notebook:** File → Download → Download .ipynb

### Flask Tips

1. **Debug mode:** Edit `app.py` last line to `debug=True`
2. **Test predictions:** Fill form → submit → see results
3. **Check logs:** Look at terminal for request logs
4. **Share link:** Can't share localhost (local only)

### Model Tips

1. **Try different hyperparameters:**
   - Change epochs: 50 → 100
   - Change batch size: 32 → 16
   - Change dropout: 0.3 → 0.4

2. **Check for overfitting:**
   - If training_loss << validation_loss = overfitting
   - Add more dropout
   - Reduce epochs

3. **Improve performance:**
   - Collect more data
   - Engineer new features
   - Try different architectures

---

## WHAT TO SUBMIT

### Minimum (Required)

1. ✅ Notebook (`.ipynb` file from Colab)
2. ✅ Dataset (`airport_security_dataset.csv`)
3. ✅ Trained model (`airport_security_ann.h5`)
4. ✅ Flask/Tkinter app (`app.py`)
5. ✅ Technical report (PDF or Word)
6. ✅ Presentation (slides)

### Recommended (Bonus Points)

7. 🌟 Model comparison analysis (3 variants)
8. 🌟 Feature importance analysis
9. 🌟 Fairness audit (per demographic group)
10. 🌟 Hyperparameter tuning log

### Nice to Have

11. 📊 Confusion matrix visualization
12. 📈 Training curves
13. 📋 Dataset documentation
14. 🔧 Code comments and explanations

---

## ESTIMATED TIMELINE

| Phase | Task | Duration |
|-------|------|----------|
| 1 | Download files | 5 min |
| 2 | Open Colab & upload notebook | 2 min |
| 3 | Run Cells 1-11 (training) | 3-5 min ⏳ |
| 4 | Download ZIP from Colab | 1 min |
| 5 | Unzip & copy app.py | 1 min |
| 6 | Run Flask app | 1 min |
| 7 | Test predictions | 5 min |
| **Total Practical Work** | **18-23 min** | |
| | | |
| 8 | Write technical report | 1-2 hours |
| 9 | Create presentation | 1-2 hours |
| **Total with Documentation** | **3-4 hours** | |

---

## SUCCESS CHECKLIST

- ✅ Colab notebook runs without errors
- ✅ Training completes successfully
- ✅ Model achieves 80%+ accuracy
- ✅ Confusion matrix looks good
- ✅ ZIP file downloads successfully
- ✅ Flask app runs on localhost:5000
- ✅ Web form displays all features
- ✅ Predictions show inspection level + confidence
- ✅ Technical report is complete
- ✅ Presentation is ready
- ✅ All files submitted to instructor

---

## Final Notes

🎓 **This project demonstrates:**
- Data preprocessing
- Feature engineering
- Model architecture design
- Training & evaluation
- Hyperparameter tuning
- Model comparison
- Deployment & API creation

💡 **Key Learning Points:**
- Why data cleaning matters
- Why stratified splitting prevents leakage
- Why class weights handle imbalance
- Why dropout prevents overfitting
- Why test set evaluation is critical

✨ **You're ready to go!**

Any questions? Review the documentation files or ask your instructor.

Good luck! 🚀
