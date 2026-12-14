
import json
import os

import joblib
import numpy as np
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder


# ==========================================
# 1. PATHS AND CONFIGURATION
# ==========================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "..", "data", "crop_yield_dataset.csv")
MODEL_DIR = os.path.join(BASE_DIR, "models")

MODEL_PATH = os.path.join(MODEL_DIR, "crop_yield_model.joblib")
BANDS_PATH = os.path.join(MODEL_DIR, "yield_bands.json")

os.makedirs(MODEL_DIR, exist_ok=True)


# ==========================================
# 2. LOAD DATASET
# ==========================================

print("\nLoading crop yield dataset...")

df = pd.read_csv(DATA_PATH)

print("Dataset shape:", df.shape)


# ==========================================
# 3. DEFINE FEATURES AND TARGET
# ==========================================

numeric_features = [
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

categorical_features = [
    "Region",
    "Crop",
    "Season",
    "Soil Type",
]

features = numeric_features + categorical_features
target = "Yield"

X = df[features]
y = df[target]


# ==========================================
# 4. CHRONOLOGICAL TRAIN-TEST SPLIT
# ==========================================

# Train on 1966-2012.
# Test on 2013-2017.

train_mask = df["Year"] <= 2012
test_mask = df["Year"] > 2012

X_train = X.loc[train_mask]
X_test = X.loc[test_mask]

y_train = y.loc[train_mask]
y_test = y.loc[test_mask]

print("\nTraining records:", len(X_train))
print("Testing records:", len(X_test))

if len(X_train) == 0 or len(X_test) == 0:
    raise ValueError("Training or testing dataset is empty.")


# ==========================================
# 5. PREPROCESSING
# ==========================================

preprocessor = ColumnTransformer(
    transformers=[
        (
            "numeric",
            "passthrough",
            numeric_features,
        ),
        (
            "categorical",
            OneHotEncoder(handle_unknown="ignore"),
            categorical_features,
        ),
    ]
)


# ==========================================
# 6. RANDOM FOREST MODEL
# ==========================================

random_forest = RandomForestRegressor(
    n_estimators=100,
    max_depth=24,
    min_samples_leaf=2,
    random_state=42,
    n_jobs=-1,
)

model = Pipeline(
    steps=[
        ("preprocessor", preprocessor),
        ("regressor", random_forest),
    ]
)


# ==========================================
# 7. TRAIN MODEL
# ==========================================

print("\nTraining Random Forest model...")
print("This may take several minutes.")

model.fit(X_train, y_train)

print("Training completed!")


# ==========================================
# 8. MODEL EVALUATION
# ==========================================

print("\nEvaluating model...")

predictions = model.predict(X_test)

mae = mean_absolute_error(y_test, predictions)
rmse = np.sqrt(mean_squared_error(y_test, predictions))
r2 = r2_score(y_test, predictions)

print("\n========== MODEL PERFORMANCE ==========")
print(f"MAE:  {mae:.2f}")
print(f"RMSE: {rmse:.2f}")
print(f"R2:   {r2:.4f}")


# ==========================================
# 9. CREATE CROP-SPECIFIC YIELD BANDS
# ==========================================

# Thresholds are calculated using training data only.

yield_bands = {}

training_data = df.loc[train_mask]

for crop, group in training_data.groupby("Crop"):
    q33 = float(group["Yield"].quantile(0.33))
    q67 = float(group["Yield"].quantile(0.67))

    yield_bands[crop] = {
        "low_max": q33,
        "medium_max": q67,
    }

with open(BANDS_PATH, "w", encoding="utf-8") as file:
    json.dump(yield_bands, file, indent=4)


# ==========================================
# 10. SAVE MODEL AND METRICS
# ==========================================

joblib.dump(model, MODEL_PATH)

metrics = {
    "model": "Random Forest Regressor",
    "training_years": "1966-2012",
    "testing_years": "2013-2017",
    "training_records": int(len(X_train)),
    "testing_records": int(len(X_test)),
    "mae": float(mae),
    "rmse": float(rmse),
    "r2_score": float(r2),
}

metrics_path = os.path.join(MODEL_DIR, "metrics.json")

with open(metrics_path, "w", encoding="utf-8") as file:
    json.dump(metrics, file, indent=4)


# ==========================================
# 11. FINAL REPORT
# ==========================================

print("\n========== SAVED FILES ==========")
print("Model:", MODEL_PATH)
print("Yield bands:", BANDS_PATH)
print("Metrics:", metrics_path)

print("\nAgriPredictAI model training finished!")
