import os
import pandas as pd

# --------------------------------------------------
# Paths
# --------------------------------------------------

INPUT_PATH = "../../data/processed/"

# --------------------------------------------------
# Load datasets
# --------------------------------------------------

eia = pd.read_csv(INPUT_PATH + "eia_features.csv")
nrel = pd.read_csv(INPUT_PATH + "nrel_features.csv")
scada = pd.read_csv(INPUT_PATH + "scada_features.csv")
uci = pd.read_csv(INPUT_PATH + "uci_features.csv")

print("=" * 60)
print("FEATURE VALIDATION")
print("=" * 60)

# --------------------------------------------------
# Expected row counts
# --------------------------------------------------

expected_rows = {
    "EIA": 1250,
    "NREL": 8760,
    "SCADA": 50530,
    "UCI": 2075259
}

datasets = {
    "EIA": eia,
    "NREL": nrel,
    "SCADA": scada,
    "UCI": uci
}

print("\nRow Count Validation")

for name, df in datasets.items():
    actual = len(df)
    expected = expected_rows[name]

    if actual == expected:
        print(f"✓ {name}: {actual} rows")
    else:
        print(f"✗ {name}: Expected {expected}, Found {actual}")

# --------------------------------------------------
# Duplicate timestamps
# --------------------------------------------------

print("\nDuplicate Timestamp Validation")

timestamp_columns = {
    "EIA": "period",
    "NREL": "timestamp",
    "SCADA": "Date/Time",
    "UCI": "timestamp"
}

for name, df in datasets.items():

    column = timestamp_columns[name]

    duplicates = df.duplicated(subset=[column]).sum()

    print(f"{name}: {duplicates} duplicate timestamps")

# --------------------------------------------------
# Missing values
# --------------------------------------------------

print("\nMissing Values")

for name, df in datasets.items():

    missing = df.isnull().sum().sum()

    print(f"{name}: {missing} missing values")

# --------------------------------------------------
# Required feature columns
# --------------------------------------------------

print("\nFeature Column Validation")

required_columns = {
    "EIA": [
        "lag_1h",
        "lag_24h",
        "rolling_mean_24h",
        "rolling_std_24h"
    ],

    "NREL": [
        "GHI_lag_1h",
        "GHI_lag_24h",
        "GHI_rolling_mean_24h",
        "GHI_rolling_std_24h"
    ],

    "SCADA": [
        "lag_10min",
        "lag_24h",
        "rolling_mean_24h",
        "rolling_std_24h"
    ],

    "UCI": [
        "lag_1min",
        "lag_24h",
        "rolling_mean_24h",
        "rolling_std_24h"
    ]
}

for name, df in datasets.items():

    print(f"\n{name}")

    for col in required_columns[name]:

        if col in df.columns:
            print(f"✓ {col}")
        else:
            print(f"✗ {col}")

# --------------------------------------------------
# Datetime order
# --------------------------------------------------

print("\nChronological Order Validation")

for name, df in datasets.items():

    time_col = timestamp_columns[name]

    ordered = pd.to_datetime(df[time_col]).is_monotonic_increasing

    if ordered:
        print(f"✓ {name} timestamps are ordered")
    else:
        print(f"✗ {name} timestamps are NOT ordered")

print("\n" + "=" * 60)
print("Feature validation completed successfully.")
print("=" * 60)