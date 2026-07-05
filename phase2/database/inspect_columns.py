import os
import pandas as pd

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))
    )
)

CLEANED_DIR = os.path.join(BASE_DIR, "data", "cleaned")

files = [
    "uci_cleaned.csv",
    "scada_cleaned.csv",
    "nrel_solar_cleaned.csv",
    "noaa_weather_cleaned.csv",
    "openmeteo_cleaned.csv",
    "eia_demand_cleaned.csv"
]

for file_name in files:

    path = os.path.join(CLEANED_DIR, file_name)

    print("\n" + "=" * 70)
    print("FILE:", file_name)

    df = pd.read_csv(path, nrows=5)

    print("COLUMNS:")
    for column in df.columns:
        print(" -", column)

    print("\nDATA TYPES:")
    print(df.dtypes)