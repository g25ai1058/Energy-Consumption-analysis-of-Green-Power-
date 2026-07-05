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


def validate_files():

    print("Starting validation of cleaned datasets...\n")

    for file_name in FILES:

        file_path = os.path.join(
            CLEANED_DIR,
            file_name
        )

        print("=" * 50)
        print("Checking:", file_name)

        if not os.path.exists(file_path):
            print("Status: FILE NOT FOUND")
            continue

        df = pd.read_csv(file_path)

        rows = len(df)
        columns = len(df.columns)
        missing = df.isnull().sum().sum()
        duplicates = df.duplicated().sum()

        print("Rows:", rows)
        print("Columns:", columns)
        print("Missing values:", missing)
        print("Duplicate rows:", duplicates)

        if missing == 0 and duplicates == 0:
            print("Status: PASSED")
        else:
            print("Status: NEEDS REVIEW")

    print("\nValidation completed.")


if __name__ == "__main__":
    validate_files()