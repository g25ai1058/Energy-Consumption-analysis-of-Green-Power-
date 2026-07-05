import os
import pandas as pd

BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

RAW_FILE = os.path.join(
    BASE_DIR,
    "data",
    "raw",
    "T1.csv"
)

OUTPUT_FILE = os.path.join(
    BASE_DIR,
    "data",
    "cleaned",
    "scada_cleaned.csv"
)


def clean_scada():

    print("Cleaning SCADA wind dataset...")

    df = pd.read_csv(RAW_FILE)

    print("Rows before cleaning:", len(df))

    # Remove duplicate rows
    df = df.drop_duplicates()

    # Convert Date/Time column to datetime
    df["Date/Time"] = pd.to_datetime(
        df["Date/Time"],
        format="%d %m %Y %H:%M",
        errors="coerce"
    )

    # Remove invalid timestamps
    df = df.dropna(subset=["Date/Time"])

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
    df = df.sort_values("Date/Time")

    # Save cleaned data
    os.makedirs(
        os.path.dirname(OUTPUT_FILE),
        exist_ok=True
    )

    df.to_csv(
        OUTPUT_FILE,
        index=False
    )

    print("Rows after cleaning:", len(df))
    print("Missing values:", df.isnull().sum().sum())
    print("SCADA cleaning completed.")
    print("Saved to:", OUTPUT_FILE)


if __name__ == "__main__":
    clean_scada()