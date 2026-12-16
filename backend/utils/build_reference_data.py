
import json
import os

import pandas as pd


BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

DATASET_PATH = os.path.join(
    BASE_DIR,
    "..",
    "data",
    "crop_yield_dataset.csv"
)

MODEL_DIR = os.path.join(BASE_DIR, "models")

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


def main():
    print("Loading dataset...")

    dataset = pd.read_csv(DATASET_PATH)

    os.makedirs(MODEL_DIR, exist_ok=True)

    # Save dropdown categories
    categories = {
        "regions": sorted(
            dataset["Region"].dropna().unique().tolist()
        ),
        "soil_types": sorted(
            dataset["Soil Type"].dropna().unique().tolist()
        ),
    }

    categories_path = os.path.join(
        MODEL_DIR,
        "categories.json"
    )

    with open(categories_path, "w", encoding="utf-8") as file:
        json.dump(categories, file, indent=2)

    print("Created categories.json")

    # Calculate historical crop reference ranges
    reference_data = {}

    for crop in dataset["Crop"].dropna().unique():

        crop_data = dataset[
            dataset["Crop"] == crop
        ]

        threshold = crop_data["Yield"].quantile(0.67)

        high_yield_data = crop_data[
            crop_data["Yield"] >= threshold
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

    references_path = os.path.join(
        MODEL_DIR,
        "crop_references.json"
    )

    with open(references_path, "w", encoding="utf-8") as file:
        json.dump(reference_data, file, indent=2)

    print("Created crop_references.json")
    print("Regions:", len(categories["regions"]))
    print("Soil types:", len(categories["soil_types"]))
    print("Crops:", len(reference_data))
    print("Reference data generation completed.")


if __name__ == "__main__":
    main()
