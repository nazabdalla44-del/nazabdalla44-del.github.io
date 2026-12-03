
import pandas as pd
import joblib
from flask import Flask, request, jsonify, render_template
import os

app = Flask(__name__)

# Define the path to the model and dataset
MODEL_PATH = os.path.join(os.path.dirname(__file__), 'hybrid_mental_health_model.joblib')
DATASET_PATH = os.path.join(os.path.dirname(__file__), 'mental_health_dataset_final.csv')

# Load the trained model
try:
    model = joblib.load(MODEL_PATH)
    print(f"Model loaded successfully from {MODEL_PATH}")
except FileNotFoundError:
    print(f"Error: Model file not found at {MODEL_PATH}. Run train_model.py first to create it.")
    exit()
except Exception as e:
    print(f"Error loading model: {e}")
    exit()

# Load the original dataset to get feature names and categories for preprocessing
try:
    df_original = pd.read_csv(DATASET_PATH)
    # Extract original features used for training, excluding target and ID columns
    original_features = df_original.drop(["User_ID", "Mental_Health_Status", "Primary_Condition"], axis=1).columns
    print(f"Original dataset loaded successfully from {DATASET_PATH} for feature reference.")
except FileNotFoundError:
    print(f"Error: Dataset file not found at {DATASET_PATH}. Please ensure the dataset is in the correct directory.")
    exit()
except Exception as e:
    print(f"Error loading original dataset: {e}")
    exit()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    user_input = request.json

    # Convert user input to DataFrame, ensuring all original features are present
    # and in the correct order for the preprocessor in the pipeline
    input_df = pd.DataFrame([user_input])

    # Reindex the input_df to match the columns used during training
    # This is crucial because the ColumnTransformer expects features in a specific order
    # and with specific names as they were during .fit()
    missing_cols = set(original_features) - set(input_df.columns)
    for c in missing_cols:
        input_df[c] = 0 # Or a suitable default/placeholder
    input_df = input_df[original_features] # Ensure order

    try:
        prediction = model.predict(input_df)
        probabilities = model.predict_proba(input_df)
        predicted_status = prediction[0]
        
        # Get probabilities for each class
        class_labels = model.classes_
        proba_dict = {label: f"{prob:.4f}" for label, prob in zip(class_labels, probabilities[0])}

        return jsonify({
            'status': 'success',
            'predicted_mental_health_status': predicted_status,
            'probabilities': proba_dict
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

if __name__ == '__main__':
    # Create a 'templates' directory if it doesn't exist
    os.makedirs('templates', exist_ok=True)
    app.run(debug=True, host='0.0.0.0', port=5000)
