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
    "eia_miso_demand.json"
)

OUTPUT_FILE = os.path.join(
    BASE_DIR,
    "data",
    "cleaned",
    "eia_demand_cleaned.csv"
)


def clean_eia():

    print("Cleaning EIA demand dataset...")

    with open(RAW_FILE, "r") as file:
        data = json.load(file)

    # EIA API response structure
    if (
        isinstance(data, dict)
        and "response" in data
        and "data" in data["response"]
    ):
        df = pd.DataFrame(data["response"]["data"])
    else:
        print("Could not find EIA data in expected JSON structure.")
        return

    print("Rows before cleaning:", len(df))
    print(
        "Missing values before cleaning:",
        df.isnull().sum().sum()
    )

    # Convert period to datetime
    if "period" in df.columns:
        df["period"] = pd.to_datetime(
            df["period"],
            errors="coerce"
        )

        df = df.dropna(subset=["period"])
        df = df.drop_duplicates(subset=["period"])
        df = df.sort_values("period")

    # Convert demand value to numeric
    if "value" in df.columns:
        df["value"] = pd.to_numeric(
            df["value"],
            errors="coerce"
        )

        # Remove impossible negative demand values
        df.loc[df["value"] < 0, "value"] = pd.NA

        # Fill missing demand values
        df["value"] = (
            df["value"]
            .interpolate()
            .ffill()
            .bfill()
        )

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

    print("EIA demand cleaning completed.")
    print("Saved to:", OUTPUT_FILE)


if __name__ == "__main__":
    clean_eia()