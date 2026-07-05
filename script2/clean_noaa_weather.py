import os
import json
import pandas as pd

BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

RAW_FILE = os.path.join(
    BASE_DIR,
    "data",
    "raw",
    "noaa_weather.json"
)

OUTPUT_FILE = os.path.join(
    BASE_DIR,
    "data",
    "cleaned",
    "noaa_weather_cleaned.csv"
)


def clean_noaa():

    print("Cleaning NOAA weather dataset...")

    # Read JSON file
    with open(RAW_FILE, "r") as file:
        data = json.load(file)

    # NOAA API data is normally inside "results"
    if isinstance(data, dict) and "results" in data:
        df = pd.DataFrame(data["results"])
    else:
        df = pd.DataFrame(data)

    print("Rows before cleaning:", len(df))

    # Remove duplicates
    df = df.drop_duplicates()

    # Convert date column to datetime
    if "date" in df.columns:
        df["date"] = pd.to_datetime(
            df["date"],
            errors="coerce"
        )

        df = df.dropna(subset=["date"])
        df = df.sort_values("date")

    # Convert value to numeric
    if "value" in df.columns:
        df["value"] = pd.to_numeric(
            df["value"],
            errors="coerce"
        )

        df["value"] = (
            df["value"]
            .interpolate()
            .ffill()
            .bfill()
        )

    # Create output directory
    os.makedirs(
        os.path.dirname(OUTPUT_FILE),
        exist_ok=True
    )

    # Save cleaned file
    df.to_csv(
        OUTPUT_FILE,
        index=False
    )

    print("Rows after cleaning:", len(df))
    print("Missing values:", df.isnull().sum().sum())
    print("NOAA cleaning completed.")
    print("Saved to:", OUTPUT_FILE)


if __name__ == "__main__":
    clean_noaa()