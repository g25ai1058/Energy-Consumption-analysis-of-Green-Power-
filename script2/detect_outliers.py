import os
import pandas as pd

BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

CLEANED_DIR = os.path.join(
    BASE_DIR,
    "data",
    "cleaned"
)

FILES = [
    "uci_cleaned.csv",
    "scada_cleaned.csv",
    "nrel_solar_cleaned.csv",
    "noaa_weather_cleaned.csv",
    "openmeteo_cleaned.csv",
    "eia_demand_cleaned.csv"
]


def detect_outliers(df, file_name):

    print("\n" + "=" * 60)
    print("Dataset:", file_name)
    print("=" * 60)

    numeric_columns = df.select_dtypes(
        include="number"
    ).columns

    if len(numeric_columns) == 0:
        print("No numeric columns found.")
        return

    total_outliers = 0

    for column in numeric_columns:

        Q1 = df[column].quantile(0.25)
        Q3 = df[column].quantile(0.75)

        IQR = Q3 - Q1

        lower_limit = Q1 - 1.5 * IQR
        upper_limit = Q3 + 1.5 * IQR

        outliers = df[
            (df[column] < lower_limit) |
            (df[column] > upper_limit)
        ]

        outlier_count = len(outliers)

        total_outliers += outlier_count

        print(
            column,
            "- Outliers:",
            outlier_count
        )

    print("Total outlier occurrences:", total_outliers)


def main():

    print("Starting outlier detection...")

    for file_name in FILES:

        file_path = os.path.join(
            CLEANED_DIR,
            file_name
        )

        if not os.path.exists(file_path):
            print("\nFile not found:", file_name)
            continue

        df = pd.read_csv(file_path)

        detect_outliers(
            df,
            file_name
        )

    print("\nOutlier detection completed.")


if __name__ == "__main__":
    main()