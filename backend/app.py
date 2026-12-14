
import json
import os

import joblib
import pandas as pd

from flask import Flask, jsonify, request
from flask_cors import CORS
from utils.recommendations import generate_recommendations


# ==========================================
# 1. APPLICATION CONFIGURATION
# ==========================================

app = Flask(__name__)
CORS(app)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(BASE_DIR, "models")

MODEL_PATH = os.path.join(
    MODEL_DIR,
    "crop_yield_model.joblib"
)

BANDS_PATH = os.path.join(
    MODEL_DIR,
    "yield_bands.json"
)

METRICS_PATH = os.path.join(
    MODEL_DIR,
    "metrics.json"
)


# ==========================================
# 2. LOAD TRAINED MODEL
# ==========================================

if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError(
        "Trained model not found. Run train_model.py first."
    )

model = joblib.load(MODEL_PATH)

with open(BANDS_PATH, "r", encoding="utf-8") as file:
    yield_bands = json.load(file)

with open(METRICS_PATH, "r", encoding="utf-8") as file:
    metrics = json.load(file)


# Load dataset categories for frontend dropdowns
DATASET_PATH = os.path.join(
    os.path.dirname(__file__),
    "../data/crop_yield_dataset.csv"
)

dataset_categories = pd.read_csv(
    DATASET_PATH,
    usecols=["Region", "Soil Type"]
)

SUPPORTED_REGIONS = sorted(
    dataset_categories["Region"].dropna().unique().tolist()
)

SUPPORTED_SOIL_TYPES = sorted(
    dataset_categories["Soil Type"].dropna().unique().tolist()
)

# ==========================================
# 3. REQUIRED INPUT FEATURES
# ==========================================

NUMERIC_FIELDS = [
    "Year",
    "Temperature",
    "Rainfall",
    "Humidity",
    "pH",
    "Nitrogen",
    "Phosphorus",
    "Potassium",
    "Fertilizer",
    "Pesticide",
]

CATEGORICAL_FIELDS = [
    "Region",
    "Crop",
    "Season",
    "Soil Type",
]

ALL_FIELDS = NUMERIC_FIELDS + CATEGORICAL_FIELDS


# ==========================================
# 4. HEALTH CHECK
# ==========================================

@app.route("/api/health", methods=["GET"])
def health():

    return jsonify({
        "success": True,
        "message": "AgriPredictAI API is running",
        "model": metrics["model"],
        "model_loaded": True,
    })


# ==========================================
# 5. MODEL INFORMATION
# ==========================================

@app.route("/api/model-info", methods=["GET"])
def model_info():

    return jsonify({
        "success": True,
        "metrics": metrics,
        "supported_crops": sorted(yield_bands.keys()),
        "supported_regions": SUPPORTED_REGIONS,
        "supported_soil_types": SUPPORTED_SOIL_TYPES,
    })


# ==========================================
# 6. CROP YIELD PREDICTION
# ==========================================

@app.route("/api/predict", methods=["POST"])
def predict():

    try:
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({
                "success": False,
                "error": "Request body must be valid JSON."
            }), 400

        missing_fields = [
            field for field in ALL_FIELDS
            if field not in data or data[field] is None
        ]

        if missing_fields:
            return jsonify({
                "success": False,
                "error": "Missing required fields.",
                "missing_fields": missing_fields,
            }), 400

        # Validate numeric inputs
        input_data = {}

        for field in NUMERIC_FIELDS:
            try:
                value = float(data[field])
            except (ValueError, TypeError):
                return jsonify({
                    "success": False,
                    "error": f"{field} must be numeric."
                }), 400

            if not pd.notna(value):
                return jsonify({
                    "success": False,
                    "error": f"{field} must be a finite number."
                }), 400

            input_data[field] = value

        # Validate categorical inputs
        for field in CATEGORICAL_FIELDS:
            value = data[field]

            if not isinstance(value, str) or not value.strip():
                return jsonify({
                    "success": False,
                    "error": f"{field} must be a non-empty string."
                }), 400

            input_data[field] = value.strip()

        crop = input_data["Crop"]

        if crop not in yield_bands:
            return jsonify({
                "success": False,
                "error": "Unsupported crop.",
                "supported_crops": sorted(yield_bands.keys()),
            }), 400

        # Generate prediction
        input_df = pd.DataFrame(
            [input_data],
            columns=ALL_FIELDS
        )

        prediction = float(model.predict(input_df)[0])

        # Crop-specific historical yield category
        bands = yield_bands[crop]

        if prediction <= bands["low_max"]:
            category = "Low"
        elif prediction <= bands["medium_max"]:
            category = "Medium"
        else:
            category = "High"

        return jsonify({
            "success": True,
            "prediction": {
                "crop": crop,
                "predicted_yield": round(prediction, 2),
                "category": category,
                "yield_unit": "As recorded in the source dataset",
            },
            "model": metrics["model"],
        })

    except Exception as error:
        app.logger.exception("Prediction failed")

        return jsonify({
            "success": False,
            "error": "Prediction could not be completed."
        }), 500



# ==========================================
# 7. CROP IMPROVEMENT RECOMMENDATIONS
# ==========================================

@app.route("/api/recommendations", methods=["POST"])
def recommendations():

    try:
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({
                "success": False,
                "error": "Request body must be valid JSON."
            }), 400

        crop = data.get("Crop")

        if not isinstance(crop, str) or not crop.strip():
            return jsonify({
                "success": False,
                "error": "A valid crop is required."
            }), 400

        if crop not in yield_bands:
            return jsonify({
                "success": False,
                "error": "Unsupported crop."
            }), 400

        required_fields = [
            "Nitrogen",
            "Phosphorus",
            "Potassium",
            "pH",
            "Temperature",
            "Rainfall",
            "Humidity",
            "Fertilizer",
            "Pesticide",
        ]

        validated_data = {"Crop": crop}

        for field in required_fields:

            try:
                value = float(data[field])
            except (KeyError, ValueError, TypeError):
                return jsonify({
                    "success": False,
                    "error": f"{field} must be numeric."
                }), 400

            import math

            if not math.isfinite(value):
                return jsonify({
                    "success": False,
                    "error": f"{field} must be a finite number."
                }), 400

            validated_data[field] = value

        result = generate_recommendations(validated_data)

        status_code = 200 if result["success"] else 400

        return jsonify(result), status_code

    except Exception:
        app.logger.exception("Recommendation generation failed")

        return jsonify({
            "success": False,
            "error": "Recommendations could not be generated."
        }), 500


# ==========================================
# 8. RUN SERVER
# ==========================================


if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )

