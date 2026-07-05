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

OUTPUT_FILE = os.path.join(
    CLEANED_DIR,
    "preprocessing_summary.csv"
)

FILES = {
    "UCI Household Power": "uci_cleaned.csv",
    "SCADA Wind": "scada_cleaned.csv",
    "NREL Solar": "nrel_solar_cleaned.csv",
    "NOAA Weather": "noaa_weather_cleaned.csv",
    "Open-Meteo Weather": "openmeteo_cleaned.csv",
    "EIA Demand": "eia_demand_cleaned.csv"
}


def create_summary():

    print("Creating preprocessing summary...\n")

    summary_data = []

    for dataset_name, file_name in FILES.items():

        file_path = os.path.join(
            CLEANED_DIR,
            file_name
        )

        if not os.path.exists(file_path):

            summary_data.append({
                "Dataset": dataset_name,
                "File": file_name,
                "Rows": 0,
                "Columns": 0,
                "Missing Values": 0,
                "Duplicate Rows": 0,
                "Status": "FILE NOT FOUND"
            })

            continue

        df = pd.read_csv(file_path)

        rows = len(df)
        columns = len(df.columns)
        missing = int(df.isnull().sum().sum())
        duplicates = int(df.duplicated().sum())

        if missing == 0 and duplicates == 0:
            status = "PASSED"
        else:
            status = "NEEDS REVIEW"

        summary_data.append({
            "Dataset": dataset_name,
            "File": file_name,
            "Rows": rows,
            "Columns": columns,
            "Missing Values": missing,
            "Duplicate Rows": duplicates,
            "Status": status
        })

    summary_df = pd.DataFrame(summary_data)

    summary_df.to_csv(
        OUTPUT_FILE,
        index=False
    )

    print(summary_df.to_string(index=False))

    print("\nPreprocessing summary created successfully.")
    print("Saved to:", OUTPUT_FILE)


if __name__ == "__main__":
    create_summary()