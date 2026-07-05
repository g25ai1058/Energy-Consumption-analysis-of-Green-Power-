import os
import pandas as pd

BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

RAW_FILE = os.path.join(
    BASE_DIR,
    "data",
    "raw",
    "household_power_consumption.txt"
)

OUTPUT_FILE = os.path.join(
    BASE_DIR,
    "data",
    "cleaned",
    "uci_cleaned.csv"
)


def clean_uci():

    print("Cleaning UCI dataset...")

    # Read raw data
    df = pd.read_csv(
        RAW_FILE,
        sep=";",
        na_values="?",
        low_memory=False
    )

    print("Rows before cleaning:", len(df))

    # Combine Date and Time
    df["timestamp"] = pd.to_datetime(
        df["Date"] + " " + df["Time"],
        format="%d/%m/%Y %H:%M:%S",
        errors="coerce"
    )

    # Remove original Date and Time
    df = df.drop(
        columns=["Date", "Time"]
    )

    # Remove duplicate rows
    df = df.drop_duplicates()

    # Remove invalid timestamps
    df = df.dropna(
        subset=["timestamp"]
    )

    # Convert measurement columns to numeric
    for column in df.columns:

        if column != "timestamp":
            df[column] = pd.to_numeric(
                df[column],
                errors="coerce"
            )

    # Fill missing numeric values using interpolation
    numeric_columns = df.select_dtypes(
        include="number"
    ).columns

    df[numeric_columns] = (
        df[numeric_columns]
        .interpolate()
        .ffill()
        .bfill()
    )

    # Sort by timestamp
    df = df.sort_values("timestamp")

    # Create cleaned directory if needed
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
    print("UCI cleaning completed.")
    print("Saved to:", OUTPUT_FILE)


if __name__ == "__main__":
    clean_uci()