import os
import pandas as pd

BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

CLEANED_DIR = os.path.join(BASE_DIR, "data", "cleaned")

FILES_AND_TIME_COLUMNS = {
    "uci_cleaned.csv": "timestamp",
    "scada_cleaned.csv": "Date/Time",
    "nrel_solar_cleaned.csv": "timestamp",
    "noaa_weather_cleaned.csv": "date",
    "openmeteo_cleaned.csv": "time",
    "eia_demand_cleaned.csv": "period"
}


def check_intervals():

    print("Starting time interval checking...\n")

    for file_name, time_column in FILES_AND_TIME_COLUMNS.items():

        file_path = os.path.join(CLEANED_DIR, file_name)

        print("=" * 60)
        print("Checking:", file_name)

        if not os.path.exists(file_path):
            print("File not found.")
            continue

        df = pd.read_csv(file_path)

        if time_column not in df.columns:
            print("Timestamp column not found:", time_column)
            continue

        df[time_column] = pd.to_datetime(
            df[time_column],
            errors="coerce"
        )

        invalid_timestamps = df[time_column].isna().sum()

        df = df.dropna(subset=[time_column])
        df = df.sort_values(time_column)

        time_difference = df[time_column].diff()

        print("Rows:", len(df))
        print("Invalid timestamps:", invalid_timestamps)

        if len(time_difference.dropna()) > 0:
            print("Most common intervals:")
            print(time_difference.value_counts().head(5))
        else:
            print("Not enough timestamps to calculate intervals.")

        print()


if __name__ == "__main__":
    check_intervals()