
import os
import pandas as pd


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATASET_PATH = os.path.join(
    BASE_DIR,
    "..",
    "data",
    "crop_yield_dataset.csv"
)

# Features to analyze
ANALYSIS_FIELDS = [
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


def load_crop_reference_data():

    dataset = pd.read_csv(DATASET_PATH)

    reference_data = {}

    for crop in dataset["Crop"].dropna().unique():

        crop_data = dataset[
            dataset["Crop"] == crop
        ].copy()

        if crop_data.empty:
            continue

        # Use the upper third of historical yield records
        high_yield_threshold = crop_data["Yield"].quantile(0.67)

        high_yield_data = crop_data[
            crop_data["Yield"] >= high_yield_threshold
        ]

        if high_yield_data.empty:
            continue

        reference_data[crop] = {}

        for field in ANALYSIS_FIELDS:

            values = pd.to_numeric(
                high_yield_data[field],
                errors="coerce"
            ).dropna()

            if values.empty:
                continue

            reference_data[crop][field] = {
                "lower": float(values.quantile(0.10)),
                "upper": float(values.quantile(0.90)),
                "median": float(values.median()),
            }

    return reference_data


CROP_REFERENCES = load_crop_reference_data()


def generate_recommendations(input_data):

    crop = input_data.get("Crop")

    if crop not in CROP_REFERENCES:
        return {
            "success": False,
            "error": "Reference data unavailable for this crop."
        }

    crop_reference = CROP_REFERENCES[crop]

    recommendations = []
    analyzed_fields = 0
    matching_fields = 0

    for field in ANALYSIS_FIELDS:

        if field not in crop_reference:
            continue

        analyzed_fields += 1

        user_value = float(input_data[field])

        reference = crop_reference[field]

        lower = reference["lower"]
        upper = reference["upper"]

        if lower <= user_value <= upper:

            matching_fields += 1

            status = "Within historical high-yield range"

            message = (
                f"{field} is within the historical "
                f"high-yield reference range."
            )

        elif user_value < lower:

            status = "Below historical high-yield range"

            message = (
                f"{field} is below the historical "
                f"high-yield reference range. "
                f"Consider reviewing this factor with "
                f"a local agricultural expert."
            )

        else:

            status = "Above historical high-yield range"

            message = (
                f"{field} is above the historical "
                f"high-yield reference range. "
                f"Consider reviewing this factor with "
                f"a local agricultural expert."
            )

        recommendations.append({
            "factor": field,
            "input_value": round(user_value, 2),
            "reference_lower": round(lower, 2),
            "reference_upper": round(upper, 2),
            "reference_median": round(
                reference["median"], 2
            ),
            "status": status,
            "message": message,
        })

    score = (
        round((matching_fields / analyzed_fields) * 100, 2)
        if analyzed_fields else 0
    )

    return {
        "success": True,
        "crop": crop,
        "recommendation_score": score,
        "matching_factors": matching_fields,
        "analyzed_factors": analyzed_fields,
        "recommendations": recommendations,
        "disclaimer": (
            "Reference ranges are derived from historical "
            "high-yield records. They show statistical "
            "associations, not guaranteed optimal conditions "
            "or causal recommendations."
        ),
    }
