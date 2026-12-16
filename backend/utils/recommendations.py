
import json
import os


BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

REFERENCES_PATH = os.path.join(
    BASE_DIR,
    "models",
    "crop_references.json"
)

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

    with open(
        REFERENCES_PATH,
        "r",
        encoding="utf-8"
    ) as file:
        return json.load(file)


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
