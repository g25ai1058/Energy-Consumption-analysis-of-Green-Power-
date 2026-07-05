import os
import pandas as pd

BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

RAW_FILE = os.path.join(
    BASE_DIR,
    "data",
    "raw",
    "nrel_solar_2022.csv"
)

OUTPUT_FILE = os.path.join(
    BASE_DIR,
    "data",
    "cleaned",
    "nrel_solar_cleaned.csv"
)


def clean_nrel():

    print("Cleaning NREL solar dataset...")

    # NREL CSV usually contains metadata rows before the actual header
    df = pd.read_csv(
        RAW_FILE,
        skiprows=2
    )

    print("Rows before cleaning:", len(df))

    # Remove duplicate rows
    df = df.drop_duplicates()

    # Replace negative irradiance values with 0
    irradiance_columns = ["GHI", "DHI", "DNI"]

    for column in irradiance_columns:
        if column in df.columns:
            df.loc[df[column] < 0, column] = 0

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

    # Create timestamp if required columns exist
    time_columns = [
        "Year", "Month", "Day",
        "Hour", "Minute"
    ]

    if all(col in df.columns for col in time_columns):

        df["timestamp"] = pd.to_datetime(
            df[time_columns]
        )

        df = df.sort_values("timestamp")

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
    print("NREL solar cleaning completed.")
    print("Saved to:", OUTPUT_FILE)


if __name__ == "__main__":
    clean_nrel()