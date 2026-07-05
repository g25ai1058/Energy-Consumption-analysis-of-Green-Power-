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
    "open_meteo_weather.json"
)

OUTPUT_FILE = os.path.join(
    BASE_DIR,
    "data",
    "cleaned",
    "openmeteo_cleaned.csv"
)


def clean_openmeteo():

    print("Cleaning Open-Meteo dataset...")

    with open(RAW_FILE, "r") as file:
        data = json.load(file)

    # Convert hourly JSON data to DataFrame
    df = pd.DataFrame(data["hourly"])

    print("Rows before cleaning:", len(df))
    print(
        "Missing values before cleaning:",
        df.isnull().sum().sum()
    )

    # Convert time column to datetime
    df["time"] = pd.to_datetime(
        df["time"],
        errors="coerce"
    )

    # Remove invalid timestamps
    df = df.dropna(subset=["time"])

    # Remove duplicate timestamps
    df = df.drop_duplicates(subset=["time"])

    # Fill missing numeric values
    numeric_columns = df.select_dtypes(
        include="number"
    ).columns

    df[numeric_columns] = (
        df[numeric_columns]
        .interpolate()
        .ffill()
        .bfill()
    )

    # Sort by time
    df = df.sort_values("time")

    print("Rows after cleaning:", len(df))
    print(
        "Missing values after cleaning:",
        df.isnull().sum().sum()
    )

    os.makedirs(
        os.path.dirname(OUTPUT_FILE),
        exist_ok=True
    )

    df.to_csv(
        OUTPUT_FILE,
        index=False
    )

    print("Open-Meteo cleaning completed.")
    print("Saved to:", OUTPUT_FILE)


if __name__ == "__main__":
    clean_openmeteo()