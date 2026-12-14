# 🌱 AgriPredictAI
### AI-Based Crop Yield Prediction and Improvement Recommendation System

AgriPredictAI is an intelligent agricultural decision-support platform that uses Machine Learning to predict crop yields and provide data-driven recommendations for improving agricultural conditions.

The system analyzes historical agricultural data, including soil nutrients, soil pH, temperature, rainfall, humidity, crop type, and other farming parameters to estimate crop yield and evaluate farm conditions against historical high-yield patterns.

---

## 🚀 Project Overview

Agriculture plays an essential role in global food security. However, farmers face several challenges, including unpredictable weather, soil nutrient imbalances, inefficient fertilizer usage, and uncertainty about crop productivity.

AgriPredictAI aims to address these challenges through Artificial Intelligence and Machine Learning.

The platform provides:

- Crop yield prediction using a trained Machine Learning model.
- Yield classification into High, Medium, and Low categories.
- Historical crop condition analysis.
- Crop improvement recommendations.
- Visual comparison of farm conditions with historical high-yield reference ranges.
- An interactive web-based dashboard.

## ✨ Key Features

### 1. AI-Based Crop Yield Prediction
- Uses a Random Forest Regression model.
- Analyzes agricultural and environmental parameters.
- Predicts estimated crop yield using historical data.
- Supports multiple crop types.

### 2. Yield Classification
Predicted yields are categorized into:

- **High:** Relatively high predicted yield.
- **Medium:** Moderate predicted yield.
- **Low:** Relatively low predicted yield.

Classification thresholds are derived from the training dataset.

### 3. Crop Improvement Recommendation Engine
Analyzes nine agricultural factors:

1. Nitrogen
2. Phosphorus
3. Potassium
4. Soil pH
5. Temperature
6. Rainfall
7. Humidity
8. Fertilizer
9. Pesticide

Each factor is compared with historical high-yield reference ranges.

The system identifies whether the supplied value is:
- Within the historical reference range.
- Below the historical reference range.
- Above the historical reference range.

### 4. Visual Factor Comparison
Displays:
- Historical reference range.
- Historical median.
- User-provided input value.

The chart helps users understand how their farm conditions compare with historical records.

### 5. Interactive Dashboard
- User-friendly agricultural dashboard.
- Crop, region, and soil-type selection.
- Prediction results and recommendation cards.
- Responsive interface for desktop and mobile devices.

---

## 🛠️ Technology Stack

| Component | Technology |
|---|---|
| Frontend | HTML5, CSS3, JavaScript |
| Backend | Python, Flask |
| Machine Learning | Scikit-learn |
| Data Processing | Pandas, NumPy |
| Model Storage | Joblib |
| Data Visualization | HTML5 Canvas |
| API Communication | REST API |
| Cross-Origin Support | Flask-CORS |
| Dataset | CSV |

---

## 🧠 Machine Learning Model

AgriPredictAI uses a **Random Forest Regressor** to estimate crop yield.

### Model Features

The model uses the following input variables:

**Numerical Features**
- Year
- Temperature
- Rainfall
- Humidity
- Soil pH
- Nitrogen
- Phosphorus
- Potassium
- Fertilizer
- Pesticide

**Categorical Features**
- Region
- Crop
- Season
- Soil Type

**Target Variable**
- Yield

### Model Configuration

- Algorithm: Random Forest Regressor
- Number of estimators: 100
- Maximum depth: 24
- Minimum samples per leaf: 2
- Random state: 42
- Categorical preprocessing: One-Hot Encoding

### Model Evaluation

The dataset was divided chronologically:

| Dataset | Records |
|---|---:|
| Training | 179,988 |
| Testing | 18,381 |
| Total | 198,369 |

The test dataset contains records from later years than the training dataset.

| Evaluation Metric | Result |
|---|---:|
| Mean Absolute Error (MAE) | 456.99 |
| Root Mean Squared Error (RMSE) | 827.74 |
| R² Score | 0.7817 |

The R² score indicates that the model explains approximately 78.17% of the variation in the chronological test dataset.

**Note:** The dataset's original yield unit has not been independently confirmed. Therefore, prediction values are expressed in the source dataset's units. These evaluation results represent historical dataset performance, not guaranteed real-world farm accuracy.

---

## 📂 Project Structure

```text
AgriPredictAI/
│
├── backend/
│   ├── models/
│   │   ├── crop_yield_model.joblib
│   │   ├── yield_bands.json
│   │   └── metrics.json
│   │
│   ├── utils/
│   │   └── recommendations.py
│   │
│   ├── app.py
│   ├── train_model.py
│   ├── requirements.txt
│   └── venv/
│
├── frontend/
│   ├── assets/
│   ├── css/
│   │   └── style.css
│   ├── js/
│   │   └── app.js
│   └── index.html
│
├── data/
│   └── crop_yield_dataset.csv
│
├── notebooks/
│
└── README.md
```

---

## ⚙️ Installation and Setup

### Prerequisites

Install the following:

- Python 3.10 or later (a compatible Python environment).
- Visual Studio Code.
- Ubuntu on WSL2 (for the development environment described below).
- Required Python packages.

### Step 1: Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

Navigate to the project:

```bash
cd AgriPredictAI
```

### Step 2: Create a Virtual Environment

Navigate to the backend:

```bash
cd backend
```

Create the environment:

```bash
python3 -m venv venv
```

Activate it:

```bash
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Train the Machine Learning Model

If the pre-trained model files are not available, run:

```bash
python train_model.py
```

The training script generates the model and supporting evaluation files in:

```text
backend/models/
```

### Step 5: Start the Backend Server

```bash
python app.py
```

The Flask backend runs at:

```text
http://127.0.0.1:5000
```

### Step 6: Start the Frontend

Open a second terminal and navigate to the project root:

```bash
cd AgriPredictAI
```

Start the frontend server:

```bash
python -m http.server 8000 --directory frontend
```

Open the application:

```text
http://127.0.0.1:8000
```

---

## 🔗 API Endpoints

The Flask backend exposes the following REST API endpoints.

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/health` | Checks backend and model status |
| GET | `/api/model-info` | Returns model metrics and supported categories |
| POST | `/api/predict` | Predicts crop yield |
| POST | `/api/recommendations` | Generates crop improvement recommendations |

### Health Check

```http
GET /api/health
```

### Model Information

```http
GET /api/model-info
```

### Crop Yield Prediction

```http
POST /api/predict
Content-Type: application/json
```

Example request:

```json
{
  "Year": 2017,
  "Region": "Example Region",
  "Crop": "Wheat",
  "Season": "Winter",
  "Temperature": 25,
  "Rainfall": 800,
  "Humidity": 60,
  "Soil Type": "Loamy",
  "pH": 6.5,
  "Nitrogen": 100,
  "Phosphorus": 40,
  "Potassium": 30,
  "Fertilizer": 100,
  "Pesticide": 10
}
```

Use valid region, season, and soil-type values returned by `/api/model-info`.

### Crop Improvement Recommendations

```http
POST /api/recommendations
Content-Type: application/json
```

Example request:

```json
{
  "Crop": "Wheat",
  "Nitrogen": 100,
  "Phosphorus": 40,
  "Potassium": 30,
  "pH": 6.5,
  "Temperature": 25,
  "Rainfall": 800,
  "Humidity": 60,
  "Fertilizer": 100,
  "Pesticide": 10
}
```

---

## 📊 Recommendation Methodology

The recommendation engine analyzes historical high-yield records for each crop.

For each of the nine agricultural factors, it calculates:

- 10th percentile: Lower reference boundary.
- Median: Central reference value.
- 90th percentile: Upper reference boundary.

The system compares user-provided values with these reference ranges and calculates a Historical Range Match Score.

**Important:** These values describe statistical patterns in historical records. They are not scientifically validated agronomic optimums, causal recommendations, or guarantees of improved crop production. Farmers should consult qualified agricultural experts before changing fertilizer, pesticide, or other farm practices.

---

## 🔮 Future Scope

AgriPredictAI can be expanded with the following capabilities:

1. **Real-Time Weather Integration:** Integrate weather APIs for updated environmental information.
2. **IoT Sensor Integration:** Collect live soil moisture, temperature, and nutrient measurements.
3. **Satellite and Drone Integration:** Analyze agricultural land using remote sensing and imagery.
4. **Deep Learning Models:** Explore advanced neural network architectures for agricultural prediction.
5. **Pest and Disease Detection:** Identify crop diseases using image recognition.
6. **Economic Analysis:** Estimate cultivation costs, expected revenue, and profitability.
7. **Explainable AI:** Provide greater transparency into the factors influencing predictions.
8. **Mobile Application:** Extend the platform to Android and iOS.
9. **Field Validation:** Evaluate predictions and recommendations using real farm observations.

---

## 🎯 Project Objectives

- Apply Machine Learning to agricultural yield prediction.
- Analyze the relationship between soil, climate, and crop productivity.
- Provide historical-data-based agricultural insights.
- Support data-driven farming decisions.
- Build an accessible and extensible agricultural AI platform.

---

## ⚠️ Disclaimer

AgriPredictAI is an educational and research-oriented agricultural decision-support project.

Predictions and recommendations are based on historical dataset patterns. They should not be treated as guaranteed crop outcomes or professional agronomic advice.

Actual crop production depends on numerous environmental, biological, geographical, and management factors that may not be represented in the dataset.

---

## 👨‍💻 Author

**AgriPredictAI Project**

AI-Based Crop Yield Prediction and Improvement Recommendation System

---

⭐ If you find this project useful, consider giving the repository a star!

**Built with Python, Machine Learning, and a vision for smarter agriculture.** 🌱
