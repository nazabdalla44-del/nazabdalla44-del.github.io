"""
AIRPORT SECURITY ANN - FLASK WEB APP
======================================
This app runs on your computer and uses the trained model from Colab.

HOW TO RUN:
1. Unzip airport_security_model.zip (creates a folder with model files)
2. Put THIS FILE (app.py) in the SAME FOLDER as the model files
3. Open terminal/command prompt in that folder
4. Run: python app.py
5. Open: http://localhost:5000 in your browser
6. Enter passenger info and click "Predict"
"""

from flask import Flask, render_template_string, request, jsonify, send_file
import sys
import numpy as np
import pickle
import tensorflow as tf
from tensorflow import keras
import os
import sqlite3
import re
import io
from datetime import datetime
from fpdf import FPDF, XPos, YPos

# Windows consoles default to a legacy codepage (e.g. cp1252) that can't
# print the checkmark/emoji characters in the startup logs below.
sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')

# ============================================================================
# INITIALIZE FLASK APP
# ============================================================================
app = Flask(__name__)

# Run from this file's folder so the model/encoder files are always found,
# even when the app is started from another directory (e.g. VS Code).
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# ============================================================================
# LOAD MODEL & PREPROCESSING FILES
# ============================================================================
print("=" * 60)
print("LOADING TRAINED MODEL & FILES...")
print("=" * 60)

try:
    model = keras.models.load_model('airport_security_ann.h5')
    print("✓ Loaded model: airport_security_ann.h5")
except FileNotFoundError:
    print("❌ ERROR: airport_security_ann.h5 not found!")
    print("   Make sure this file is in the same folder as app.py")
    exit()

try:
    with open('label_encoders.pkl', 'rb') as f:
        label_encoders = pickle.load(f)
    print("✓ Loaded encoders: label_encoders.pkl")
except FileNotFoundError:
    print("❌ ERROR: label_encoders.pkl not found!")
    exit()

try:
    with open('y_encoder.pkl', 'rb') as f:
        y_encoder = pickle.load(f)
    print("✓ Loaded label encoder: y_encoder.pkl")
except FileNotFoundError:
    print("❌ ERROR: y_encoder.pkl not found!")
    exit()

try:
    with open('scaler.pkl', 'rb') as f:
        scaler = pickle.load(f)
    print("✓ Loaded scaler: scaler.pkl")
except FileNotFoundError:
    print("❌ ERROR: scaler.pkl not found!")
    exit()

print("\n✓ ALL FILES LOADED SUCCESSFULLY")
print("=" * 60)

# ============================================================================
# FEATURE ORDER (MUST MATCH TRAINING)
# ============================================================================
FEATURE_ORDER = [
    'age', 'gender', 'flight_type', 'num_bags', 'carry_on_weight',
    'checked_bag_weight', 'total_bag_weight', 'num_electronics',
    'num_liquids', 'power_bank', 'previous_travel_history',
    'security_alert', 'travel_class', 'ticket_type'
]

# ============================================================================
# PREDICTION FUNCTION
# ============================================================================
def predict_inspection_level(passenger_data):
    """
    Takes passenger data dict and returns inspection level + confidence
    """
    try:
        # Create feature vector in correct order
        features = []
        for feat in FEATURE_ORDER:
            value = passenger_data.get(feat)

            # Encode categorical features
            if feat in label_encoders:
                value = label_encoders[feat].transform([value])[0]
            else:
                value = float(value)

            features.append(value)

        # Convert to numpy array and reshape
        features_array = np.array(features).reshape(1, -1)

        # Scale features
        features_scaled = scaler.transform(features_array)

        # Make prediction
        prediction_probs = model.predict(features_scaled, verbose=0)
        prediction_class = np.argmax(prediction_probs[0])
        confidence = float(prediction_probs[0][prediction_class]) * 100

        # Decode class label
        inspection_level = y_encoder.classes_[prediction_class]

        return {
            'success': True,
            'inspection_level': inspection_level,
            'confidence': round(confidence, 2),
            'all_probabilities': {
                y_encoder.classes_[i]: round(float(prediction_probs[0][i]) * 100, 2)
                for i in range(len(y_encoder.classes_))
            }
        }

    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }

# ============================================================================
# MODEL METRICS (read from EVALUATION_SUMMARY.txt, shown in footer)
# ============================================================================
MODEL_METRICS = {
    'architecture': 'N/A',
    'accuracy': 'N/A',
    'f1_score': 'N/A',
}

def load_evaluation_summary():
    path = 'EVALUATION_SUMMARY.txt'
    if not os.path.exists(path):
        return
    with open(path, 'r', encoding='utf-8') as f:
        text = f.read()

    layers_match = re.search(r'Layers:\s*(.+)', text)
    accuracy_match = re.search(r'Accuracy:\s*[\d.]+\s*\(([\d.]+)%\)', text)
    f1_match = re.search(r'F1-Score:\s*([\d.]+)', text)

    if layers_match:
        MODEL_METRICS['architecture'] = layers_match.group(1).strip()
    if accuracy_match:
        MODEL_METRICS['accuracy'] = accuracy_match.group(1).strip() + '%'
    if f1_match:
        MODEL_METRICS['f1_score'] = f1_match.group(1).strip()

load_evaluation_summary()

DEVELOPER_NAME = "Nazy"

# ============================================================================
# PREDICTION HISTORY (SQLite)
# ============================================================================
DB_PATH = 'prediction_history.db'

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            age TEXT, gender TEXT, flight_type TEXT, num_bags TEXT,
            carry_on_weight TEXT, checked_bag_weight TEXT, total_bag_weight TEXT,
            num_electronics TEXT, num_liquids TEXT, power_bank TEXT,
            previous_travel_history TEXT, security_alert TEXT,
            travel_class TEXT, ticket_type TEXT,
            predicted_class TEXT, confidence REAL
        )
    ''')
    conn.commit()
    conn.close()

init_db()

def log_prediction(passenger_data, inspection_level, confidence):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        INSERT INTO predictions (
            timestamp, age, gender, flight_type, num_bags, carry_on_weight,
            checked_bag_weight, total_bag_weight, num_electronics, num_liquids,
            power_bank, previous_travel_history, security_alert, travel_class,
            ticket_type, predicted_class, confidence
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        *(str(passenger_data.get(feat, '')) for feat in FEATURE_ORDER),
        inspection_level, confidence
    ))
    conn.commit()
    new_id = c.lastrowid
    conn.close()
    return new_id

# ============================================================================
# FEATURE IMPORTANCE (perturbation-based, per-prediction)
# ============================================================================
FEATURE_INDEX = {feat: i for i, feat in enumerate(FEATURE_ORDER)}

RANGES = {
    'age': (1, 120),
    'num_bags': (0, 10),
    'carry_on_weight': (0, 50),
    'checked_bag_weight': (0, 50),
    'total_bag_weight': (0, 100),
    'num_electronics': (0, 10),
    'num_liquids': (0, 10),
    'previous_travel_history': (0, 100),
}

NUMERIC_STEPS = {
    'age': 5, 'num_bags': 1, 'carry_on_weight': 2.0, 'checked_bag_weight': 3.0,
    'total_bag_weight': 3.0, 'num_electronics': 1, 'num_liquids': 1,
    'previous_travel_history': 3,
}

CATEGORICAL_ALTERNATES = {
    'gender': ['Male', 'Female'],
    'flight_type': ['Domestic', 'International'],
    'power_bank': ['Yes', 'No'],
    'security_alert': ['Yes', 'No'],
    'travel_class': ['Economy', 'Business', 'First'],
    'ticket_type': ['One-way', 'Round-trip'],
}

FEATURE_LABELS = {
    'age': 'passenger age',
    'gender': 'gender',
    'flight_type': 'flight type',
    'num_bags': 'number of bags',
    'carry_on_weight': 'carry-on weight',
    'checked_bag_weight': 'checked bag weight',
    'total_bag_weight': 'total bag weight',
    'num_electronics': 'number of electronics',
    'num_liquids': 'number of liquids',
    'power_bank': 'power bank possession',
    'previous_travel_history': 'travel history',
    'security_alert': 'security alert flag',
    'travel_class': 'travel class',
    'ticket_type': 'ticket type',
}

def encode_features(passenger_data):
    """Encode a passenger dict into the raw (unscaled) feature vector."""
    features = []
    for feat in FEATURE_ORDER:
        value = passenger_data.get(feat)
        if feat in label_encoders:
            value = label_encoders[feat].transform([value])[0]
        else:
            value = float(value)
        features.append(value)
    return features

def explain_prediction(passenger_data, predicted_class_name):
    """
    Perturb each feature slightly (numeric: +/- a step, categorical: swap to
    each alternate value) and measure how much the predicted class's
    probability shifts. Returns the top 2-3 human-readable feature labels.
    """
    try:
        base_features = encode_features(passenger_data)
        class_index = list(y_encoder.classes_).index(predicted_class_name)
    except Exception:
        return []

    variants = []
    for feat in FEATURE_ORDER:
        idx = FEATURE_INDEX[feat]
        if feat in NUMERIC_STEPS:
            lo, hi = RANGES.get(feat, (None, None))
            step = NUMERIC_STEPS[feat]
            for direction in (1, -1):
                vec = list(base_features)
                new_val = vec[idx] + direction * step
                if lo is not None:
                    new_val = max(lo, min(hi, new_val))
                vec[idx] = new_val
                variants.append((feat, vec))
        else:
            for alt in CATEGORICAL_ALTERNATES.get(feat, []):
                if alt == passenger_data.get(feat):
                    continue
                vec = list(base_features)
                vec[idx] = label_encoders[feat].transform([alt])[0]
                variants.append((feat, vec))

    if not variants:
        return []

    try:
        batch = np.array([v for _, v in variants])
        batch_scaled = scaler.transform(batch)
        variant_probs = model.predict(batch_scaled, verbose=0)[:, class_index]

        base_scaled = scaler.transform(np.array([base_features]))
        base_prob = model.predict(base_scaled, verbose=0)[0][class_index]
    except Exception:
        return []

    impact = {}
    for (feat, _), prob in zip(variants, variant_probs):
        shift = abs(float(base_prob) - float(prob))
        impact[feat] = max(impact.get(feat, 0.0), shift)

    ranked = sorted(impact.items(), key=lambda x: x[1], reverse=True)
    return [FEATURE_LABELS.get(f, f) for f, s in ranked[:3] if s > 0.01]

def build_explanation_text(top_features):
    if not top_features:
        return "No single input feature had a dominant effect on this prediction."
    if len(top_features) == 1:
        return f"This result was primarily driven by {top_features[0]}."
    return "This result was primarily driven by " + ", ".join(top_features[:-1]) + f", and {top_features[-1]}."

# ============================================================================
# PDF REPORT GENERATION
# ============================================================================
RISK_COLORS = {
    'Normal': (34, 197, 94),
    'Secondary': (202, 138, 4),
    'High-Risk': (220, 38, 38),
}

def generate_pdf_report(passenger_data, inspection_level, confidence, timestamp):
    pdf = FPDF()
    pdf.add_page()

    pdf.set_font('Helvetica', 'B', 18)
    pdf.set_text_color(30, 41, 59)
    pdf.cell(0, 12, text='Airport Security Inspection Report', new_x=XPos.LMARGIN, new_y=YPos.NEXT, align='C')

    pdf.set_font('Helvetica', '', 10)
    pdf.set_text_color(100, 116, 139)
    pdf.cell(0, 8, text=f'Generated: {timestamp}', new_x=XPos.LMARGIN, new_y=YPos.NEXT, align='C')

    pdf.ln(4)
    pdf.set_draw_color(203, 213, 225)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(8)

    pdf.set_font('Helvetica', 'B', 13)
    pdf.set_text_color(30, 41, 59)
    pdf.cell(0, 8, text='Passenger Information', new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    pdf.set_font('Helvetica', '', 11)
    pdf.set_text_color(30, 30, 30)
    for feat in FEATURE_ORDER:
        label = FEATURE_LABELS.get(feat, feat).title()
        value = passenger_data.get(feat, '')
        pdf.cell(0, 7, text=f'{label}: {value}', new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    pdf.ln(4)
    pdf.set_font('Helvetica', 'B', 13)
    pdf.set_text_color(30, 41, 59)
    pdf.cell(0, 8, text='Prediction Result', new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    color = RISK_COLORS.get(inspection_level, (30, 30, 30))
    pdf.set_font('Helvetica', 'B', 12)
    pdf.set_text_color(*color)
    pdf.cell(0, 8, text=f'Inspection Level: {inspection_level}', new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    pdf.set_font('Helvetica', '', 11)
    pdf.set_text_color(30, 30, 30)
    pdf.cell(0, 7, text=f'Confidence: {confidence}%', new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    pdf.ln(10)
    pdf.set_font('Helvetica', 'I', 9)
    pdf.set_text_color(100, 116, 139)
    pdf.multi_cell(0, 5, text=(
        'This report was generated automatically by the AI Airport Security Assistant '
        'model and is intended for internal reference. It does not replace manual security review.'
    ))

    return bytes(pdf.output())

# ============================================================================
# HTML TEMPLATE
# ============================================================================
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Airport Security Inspector AI</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: #0D2B2E;
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: flex-start;
            padding: 30px 20px;
            color: #F4F1EA;
        }

        .container {
            background: #123A3D;
            border: 1px solid #1F4A4E;
            border-radius: 12px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.55);
            max-width: 700px;
            width: 100%;
            padding: 32px 40px 24px;
        }

        .app-header {
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            padding-bottom: 18px;
            margin-bottom: 24px;
            border-bottom: 1px solid #1F4A4E;
            gap: 16px;
        }

        .app-header h1 {
            color: #F4F1EA;
            font-size: 22px;
            margin-bottom: 6px;
        }

        .app-header .subtitle {
            color: #9FB8B5;
            font-size: 13px;
        }

        .header-right {
            text-align: right;
            flex-shrink: 0;
        }

        .header-right .dev-credit {
            color: #9FB8B5;
            font-size: 12px;
            margin-top: 8px;
        }

        .nav-link {
            display: inline-block;
            font-size: 12px;
            color: #F0A500;
            text-decoration: none;
            border: 1px solid #F0A500;
            padding: 6px 12px;
            border-radius: 6px;
            transition: background 0.2s;
        }

        .nav-link:hover {
            background: rgba(240,165,0,0.12);
        }

        .form-group {
            margin-bottom: 18px;
        }

        label {
            display: block;
            margin-bottom: 6px;
            color: #F4F1EA;
            font-weight: 600;
            font-size: 14px;
        }

        .hint {
            display: block;
            margin-top: 4px;
            font-size: 11px;
            color: #9FB8B5;
        }

        input, select {
            width: 100%;
            padding: 10px 12px;
            background: #0A2224;
            border: 1px solid #1F4A4E;
            border-radius: 6px;
            font-size: 14px;
            color: #F4F1EA;
            transition: border-color 0.3s;
        }

        input:focus, select:focus {
            outline: none;
            border-color: #F0A500;
        }

        .form-row {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 20px;
        }

        .button-row {
            display: flex;
            gap: 12px;
            margin-top: 20px;
        }

        button {
            flex: 1;
            padding: 12px;
            border: none;
            border-radius: 6px;
            font-size: 15px;
            font-weight: 600;
            cursor: pointer;
            transition: transform 0.2s;
        }

        button:active {
            transform: translateY(0);
        }

        #predictBtn {
            background: linear-gradient(135deg, #F0A500 0%, #D99400 100%);
            color: #0D2B2E;
        }

        #predictBtn:hover {
            transform: translateY(-2px);
        }

        #clearBtn {
            background: transparent;
            border: 1px solid #1F4A4E;
            color: #9FB8B5;
        }

        #clearBtn:hover {
            background: #1A4448;
        }

        #downloadBtn {
            display: none;
            width: 100%;
            margin-top: 14px;
            background: transparent;
            border: 1px solid #F0A500;
            color: #F0A500;
        }

        #downloadBtn:hover {
            background: rgba(240,165,0,0.12);
        }

        .result {
            margin-top: 26px;
            padding: 20px;
            border-radius: 8px;
            text-align: center;
            display: none;
        }

        .result.show {
            display: block;
        }

        .result.normal {
            background: rgba(61,163,93,0.12);
            border: 1px solid #3DA35D;
            color: #B9E8C4;
        }

        .result.secondary {
            background: rgba(240,165,0,0.12);
            border: 1px solid #F0A500;
            color: #FFDFA3;
        }

        .result.highrisk {
            background: rgba(229,72,77,0.12);
            border: 1px solid #E5484D;
            color: #FFC2C2;
        }

        .result-title {
            font-size: 22px;
            font-weight: 700;
            margin-bottom: 4px;
        }

        .result-confidence {
            font-size: 15px;
            margin-bottom: 18px;
            color: #9FB8B5;
        }

        .prob-bars {
            text-align: left;
        }

        .prob-row {
            display: flex;
            align-items: center;
            gap: 10px;
            margin-bottom: 8px;
        }

        .prob-label {
            width: 90px;
            font-size: 12px;
            color: #9FB8B5;
            flex-shrink: 0;
        }

        .prob-track {
            flex: 1;
            height: 22px;
            background: #0A2224;
            border-radius: 6px;
            overflow: hidden;
        }

        .prob-fill {
            height: 100%;
            transition: width 0.4s ease;
        }

        .prob-pct {
            width: 48px;
            text-align: right;
            font-size: 12px;
            color: #9FB8B5;
            flex-shrink: 0;
        }

        .explanation {
            margin-top: 16px;
            padding: 10px 14px;
            background: rgba(240,165,0,0.10);
            border-left: 3px solid #F0A500;
            border-radius: 6px;
            font-size: 13px;
            color: #9FB8B5;
            text-align: left;
        }

        .save-confirm {
            margin-top: 12px;
            display: flex;
            align-items: center;
            gap: 10px;
            font-size: 11px;
            color: #7A9A97;
            text-align: left;
        }

        .save-confirm .save-check {
            color: #F0A500;
        }

        .save-confirm .save-history-link {
            color: #F0A500;
            text-decoration: none;
            font-weight: 600;
        }

        .save-confirm .save-history-link:hover {
            text-decoration: underline;
        }

        .error {
            background: rgba(229,72,77,0.12);
            border: 1px solid #E5484D;
            color: #FFC2C2;
            padding: 15px;
            border-radius: 6px;
            margin-top: 20px;
        }

        .loading {
            display: none;
            text-align: center;
            color: #F0A500;
            font-weight: 600;
            margin-top: 20px;
        }

        .footer-metrics {
            margin-top: 26px;
            padding-top: 14px;
            border-top: 1px solid #1F4A4E;
            font-size: 11px;
            color: #9FB8B5;
            text-align: center;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="app-header">
            <div>
                <h1>✈️ AI Airport Security Assistant</h1>
                <p class="subtitle">Predict passenger inspection level using Artificial Neural Network</p>
            </div>
            <div class="header-right">
                <a class="nav-link" href="/history">📋 View History</a>
                <div class="dev-credit">Developed by {{ dev_name }}</div>
            </div>
        </div>

        <form id="predictionForm">
            <div class="form-row">
                <div class="form-group">
                    <label>Age *</label>
                    <input type="number" name="age" min="1" max="120" required placeholder="e.g., 35">
                    <small class="hint">Valid range: 1–120</small>
                </div>
                <div class="form-group">
                    <label>Gender *</label>
                    <select name="gender" required>
                        <option value="">-- Select --</option>
                        <option value="Male">Male</option>
                        <option value="Female">Female</option>
                    </select>
                    <small class="hint">Male / Female</small>
                </div>
            </div>

            <div class="form-row">
                <div class="form-group">
                    <label>Flight Type *</label>
                    <select name="flight_type" required>
                        <option value="">-- Select --</option>
                        <option value="Domestic">Domestic</option>
                        <option value="International">International</option>
                    </select>
                    <small class="hint">Domestic / International</small>
                </div>
                <div class="form-group">
                    <label>Number of Bags *</label>
                    <input type="number" name="num_bags" min="0" max="10" required placeholder="e.g., 2">
                    <small class="hint">Valid range: 0–10</small>
                </div>
            </div>

            <div class="form-row">
                <div class="form-group">
                    <label>Carry-on Weight (kg) *</label>
                    <input type="number" name="carry_on_weight" min="0" max="50" step="0.1" required placeholder="e.g., 5.5">
                    <small class="hint">Valid range: 0–50 kg</small>
                </div>
                <div class="form-group">
                    <label>Checked Bag Weight (kg) *</label>
                    <input type="number" name="checked_bag_weight" min="0" max="50" step="0.1" required placeholder="e.g., 20.0">
                    <small class="hint">Valid range: 0–50 kg</small>
                </div>
            </div>

            <div class="form-row">
                <div class="form-group">
                    <label>Total Bag Weight (kg) *</label>
                    <input type="number" name="total_bag_weight" min="0" max="100" step="0.1" required placeholder="auto-calculated">
                    <small class="hint">Auto-calculated: carry-on + checked</small>
                </div>
                <div class="form-group">
                    <label>Number of Electronics *</label>
                    <input type="number" name="num_electronics" min="0" max="10" required placeholder="e.g., 1">
                    <small class="hint">Valid range: 0–10</small>
                </div>
            </div>

            <div class="form-row">
                <div class="form-group">
                    <label>Number of Liquids *</label>
                    <input type="number" name="num_liquids" min="0" max="10" required placeholder="e.g., 0">
                    <small class="hint">Valid range: 0–10</small>
                </div>
                <div class="form-group">
                    <label>Power Bank *</label>
                    <select name="power_bank" required>
                        <option value="">-- Select --</option>
                        <option value="Yes">Yes</option>
                        <option value="No">No</option>
                    </select>
                    <small class="hint">Yes / No</small>
                </div>
            </div>

            <div class="form-row">
                <div class="form-group">
                    <label>Previous Travel History (trips) *</label>
                    <input type="number" name="previous_travel_history" min="0" max="100" required placeholder="e.g., 5">
                    <small class="hint">Valid range: 0–100 trips</small>
                </div>
                <div class="form-group">
                    <label>Security Alert *</label>
                    <select name="security_alert" required>
                        <option value="">-- Select --</option>
                        <option value="Yes">Yes</option>
                        <option value="No">No</option>
                    </select>
                    <small class="hint">Yes / No</small>
                </div>
            </div>

            <div class="form-row">
                <div class="form-group">
                    <label>Travel Class *</label>
                    <select name="travel_class" required>
                        <option value="">-- Select --</option>
                        <option value="Economy">Economy</option>
                        <option value="Business">Business</option>
                        <option value="First">First</option>
                    </select>
                    <small class="hint">Economy / Business / First</small>
                </div>
                <div class="form-group">
                    <label>Ticket Type *</label>
                    <select name="ticket_type" required>
                        <option value="">-- Select --</option>
                        <option value="One-way">One-way</option>
                        <option value="Round-trip">Round-trip</option>
                    </select>
                    <small class="hint">One-way / Round-trip</small>
                </div>
            </div>

            <div class="button-row">
                <button type="submit" id="predictBtn">🔍 Predict Inspection Level</button>
                <button type="button" id="clearBtn">Clear</button>
            </div>
        </form>

        <div class="loading" id="loading">Analyzing passenger profile...</div>

        <div class="result" id="result"></div>

        <button type="button" id="downloadBtn">📄 Download Report</button>

        <div class="footer-metrics">
            Model: {{ metrics.architecture }} ANN &nbsp;|&nbsp;
            Test Accuracy: {{ metrics.accuracy }} &nbsp;|&nbsp;
            F1-Score: {{ metrics.f1_score }}
        </div>
    </div>

    <script>
        let lastPrediction = null;

        function colorForClass(name) {
            const n = name.toLowerCase();
            if (n.includes('normal')) return '#3DA35D';
            if (n.includes('secondary')) return '#F0A500';
            if (n.includes('high')) return '#E5484D';
            return '#9FB8B5';
        }

        document.getElementById('predictionForm').addEventListener('submit', async (e) => {
            e.preventDefault();

            const formData = new FormData(e.target);
            const data = Object.fromEntries(formData);

            // Auto-calculate total bag weight
            data.total_bag_weight = (
                parseFloat(data.carry_on_weight) +
                parseFloat(data.checked_bag_weight)
            ).toFixed(1);

            document.getElementById('loading').style.display = 'block';
            document.getElementById('result').classList.remove('show');
            document.getElementById('downloadBtn').style.display = 'none';

            try {
                const response = await fetch('/predict', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify(data)
                });

                const result = await response.json();
                document.getElementById('loading').style.display = 'none';

                if (result.success) {
                    const level = result.inspection_level;
                    const confidence = result.confidence;
                    const levelClass = level.toLowerCase().replace('-', '');

                    let barsHtml = '<div class="prob-bars">';
                    for (const [className, prob] of Object.entries(result.all_probabilities)) {
                        const color = colorForClass(className);
                        barsHtml += `
                            <div class="prob-row">
                                <div class="prob-label">${className}</div>
                                <div class="prob-track">
                                    <div class="prob-fill" style="width: ${prob}%; background: ${color};"></div>
                                </div>
                                <div class="prob-pct">${prob}%</div>
                            </div>`;
                    }
                    barsHtml += '</div>';

                    const historyLink = result.prediction_id
                        ? `/history?highlight=${result.prediction_id}#row-${result.prediction_id}`
                        : '/history';

                    let html = `
                        <div class="result ${levelClass} show">
                            <div class="result-title">🎯 ${level}</div>
                            <div class="result-confidence">${confidence}% Confidence</div>
                            ${barsHtml}
                            <div class="explanation">💡 ${result.explanation || ''}</div>
                            <div class="save-confirm">
                                <span class="save-check">✓ Saved to history</span>
                                <a class="save-history-link" href="${historyLink}">View in History</a>
                            </div>
                        </div>
                    `;
                    document.getElementById('result').innerHTML = html;

                    lastPrediction = {
                        passenger_data: data,
                        inspection_level: result.inspection_level,
                        confidence: result.confidence
                    };
                    document.getElementById('downloadBtn').style.display = 'block';
                } else {
                    document.getElementById('result').innerHTML = `
                        <div class="error">
                            <strong>Error:</strong> ${result.error}
                        </div>
                    `;
                    document.getElementById('result').classList.add('show');
                }
            } catch (error) {
                document.getElementById('loading').style.display = 'none';
                document.getElementById('result').innerHTML = `
                    <div class="error">
                        <strong>Connection Error:</strong> ${error.message}
                    </div>
                `;
                document.getElementById('result').classList.add('show');
            }
        });

        document.getElementById('clearBtn').addEventListener('click', () => {
            document.getElementById('predictionForm').reset();
            document.getElementById('result').classList.remove('show');
            document.getElementById('result').innerHTML = '';
            document.getElementById('downloadBtn').style.display = 'none';
            lastPrediction = null;
        });

        document.getElementById('downloadBtn').addEventListener('click', async () => {
            if (!lastPrediction) return;
            try {
                const response = await fetch('/download_report', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(lastPrediction)
                });
                const blob = await response.blob();
                const url = window.URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = 'security_report.pdf';
                document.body.appendChild(a);
                a.click();
                a.remove();
                window.URL.revokeObjectURL(url);
            } catch (error) {
                alert('Could not generate report: ' + error.message);
            }
        });
    </script>
</body>
</html>
"""

HISTORY_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Prediction History</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }

        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: #0D2B2E;
            min-height: 100vh;
            padding: 30px 20px;
            color: #F4F1EA;
        }

        .container {
            background: #123A3D;
            border: 1px solid #1F4A4E;
            border-radius: 12px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.55);
            max-width: 1100px;
            margin: 0 auto;
            padding: 32px 40px;
        }

        .history-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding-bottom: 18px;
            margin-bottom: 20px;
            border-bottom: 1px solid #1F4A4E;
        }

        .history-header h1 {
            color: #F4F1EA;
            font-size: 20px;
        }

        .nav-link {
            font-size: 12px;
            color: #F0A500;
            text-decoration: none;
            border: 1px solid #F0A500;
            padding: 6px 12px;
            border-radius: 6px;
        }

        .nav-link:hover {
            background: rgba(240,165,0,0.12);
        }

        .table-wrap {
            overflow-x: auto;
        }

        table {
            width: 100%;
            border-collapse: collapse;
            font-size: 12px;
            white-space: nowrap;
        }

        th, td {
            padding: 8px 10px;
            text-align: left;
            border-bottom: 1px solid #1F4A4E;
        }

        th {
            color: #7A9A97;
            font-weight: 600;
            text-transform: uppercase;
            font-size: 10px;
            letter-spacing: 0.03em;
        }

        td {
            color: #9FB8B5;
        }

        .pill {
            display: inline-block;
            padding: 3px 10px;
            border-radius: 20px;
            font-size: 11px;
            font-weight: 600;
        }

        .pill.normal { background: rgba(61,163,93,0.18); color: #B9E8C4; }
        .pill.secondary { background: rgba(240,165,0,0.18); color: #FFDFA3; }
        .pill.highrisk { background: rgba(229,72,77,0.18); color: #FFC2C2; }

        .empty {
            color: #9FB8B5;
            font-size: 13px;
            padding: 20px 0;
        }

        @keyframes flashRow {
            from { background: rgba(240,165,0,0.35); }
            to { background: transparent; }
        }

        tr.highlight-flash {
            animation: flashRow 2s ease;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="history-header">
            <h1>📋 Prediction History (last 10)</h1>
            <a class="nav-link" href="/">&larr; Back to Predictor</a>
        </div>

        {% if rows %}
        <div class="table-wrap">
            <table>
                <thead>
                    <tr>
                        <th>Timestamp</th>
                        <th>Prediction</th>
                        <th>Confidence</th>
                        <th>Age</th>
                        <th>Gender</th>
                        <th>Flight Type</th>
                        <th>Bags</th>
                        <th>Carry-on (kg)</th>
                        <th>Checked (kg)</th>
                        <th>Total (kg)</th>
                        <th>Electronics</th>
                        <th>Liquids</th>
                        <th>Power Bank</th>
                        <th>Travel History</th>
                        <th>Security Alert</th>
                        <th>Travel Class</th>
                        <th>Ticket Type</th>
                    </tr>
                </thead>
                <tbody>
                    {% for row in rows %}
                    <tr id="row-{{ row.id }}">
                        <td>{{ row.timestamp }}</td>
                        <td><span class="pill {{ row.predicted_class.lower().replace('-', '') }}">{{ row.predicted_class }}</span></td>
                        <td>{{ row.confidence }}%</td>
                        <td>{{ row.age }}</td>
                        <td>{{ row.gender }}</td>
                        <td>{{ row.flight_type }}</td>
                        <td>{{ row.num_bags }}</td>
                        <td>{{ row.carry_on_weight }}</td>
                        <td>{{ row.checked_bag_weight }}</td>
                        <td>{{ row.total_bag_weight }}</td>
                        <td>{{ row.num_electronics }}</td>
                        <td>{{ row.num_liquids }}</td>
                        <td>{{ row.power_bank }}</td>
                        <td>{{ row.previous_travel_history }}</td>
                        <td>{{ row.security_alert }}</td>
                        <td>{{ row.travel_class }}</td>
                        <td>{{ row.ticket_type }}</td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>
        {% else %}
        <p class="empty">No predictions logged yet. Make a prediction from the main page first.</p>
        {% endif %}
    </div>

    <script>
        (function() {
            const params = new URLSearchParams(window.location.search);
            const highlightId = params.get('highlight');
            if (!highlightId) return;
            const row = document.getElementById('row-' + highlightId);
            if (!row) return;
            row.scrollIntoView({ behavior: 'smooth', block: 'center' });
            row.classList.add('highlight-flash');
        })();
    </script>
</body>
</html>
"""

# ============================================================================
# FLASK ROUTES
# ============================================================================

@app.route('/')
def home():
    """Render the main web form"""
    return render_template_string(HTML_TEMPLATE, dev_name=DEVELOPER_NAME, metrics=MODEL_METRICS)

@app.route('/predict', methods=['POST'])
def predict():
    """API endpoint for predictions"""
    data = request.json
    result = predict_inspection_level(data)

    if result['success']:
        result['prediction_id'] = log_prediction(data, result['inspection_level'], result['confidence'])
        top_features = explain_prediction(data, result['inspection_level'])
        result['explanation'] = build_explanation_text(top_features)

    return jsonify(result)

@app.route('/history')
def history():
    """Show the last 10 logged predictions"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute('SELECT * FROM predictions ORDER BY id DESC LIMIT 10')
    rows = c.fetchall()
    conn.close()
    return render_template_string(HISTORY_TEMPLATE, rows=rows)

@app.route('/download_report', methods=['POST'])
def download_report():
    """Generate a one-page PDF summary of a single prediction"""
    data = request.json or {}
    passenger_data = data.get('passenger_data', {})
    inspection_level = data.get('inspection_level', 'Unknown')
    confidence = data.get('confidence', '')
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    pdf_bytes = generate_pdf_report(passenger_data, inspection_level, confidence, timestamp)
    buffer = io.BytesIO(pdf_bytes)
    filename = f'security_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf'
    return send_file(buffer, mimetype='application/pdf', as_attachment=True, download_name=filename)

# ============================================================================
# START APP
# ============================================================================

if __name__ == '__main__':
    print("\n" + "=" * 60)
    print("FLASK APP STARTING...")
    print("=" * 60)
    print("\n🌐 Open your browser and go to:")
    print("   http://localhost:5000")
    print("\n(Press Ctrl+C to stop the server)")
    print("=" * 60 + "\n")

    app.run(debug=True, port=5000)
