# ==================================================
# ENERGY DEMAND ANOMALY DETECTION
# USING ISOLATION FOREST
# ==================================================

import os
import joblib
import pandas as pd

from sklearn.ensemble import IsolationForest


# ==================================================
# 1. DEFINE PROJECT PATHS
# ==================================================

# Current file:
# phase3/modeling/anomaly_detection.py

PROJECT_ROOT = os.path.abspath(
    os.path.join(
        os.path.dirname(__file__),
        "../.."
    )
)

DATA_PATH = os.path.join(
    PROJECT_ROOT,
    "data",
    "processed",
    "eia_features.csv"
)

MODEL_DIR = os.path.join(
    PROJECT_ROOT,
    "phase3",
    "models"
)

RESULTS_DIR = os.path.join(
    PROJECT_ROOT,
    "phase3",
    "results"
)

os.makedirs(
    MODEL_DIR,
    exist_ok=True
)

os.makedirs(
    RESULTS_DIR,
    exist_ok=True
)


# ==================================================
# 2. LOAD DATASET
# ==================================================

print("=" * 60)
print("ENERGY DEMAND ANOMALY DETECTION")
print("=" * 60)

print("\nLoading dataset...")

df = pd.read_csv(
    DATA_PATH
)

print("Dataset loaded successfully.")
print("Dataset shape:", df.shape)


# ==================================================
# 3. PREPROCESS DATA
# ==================================================

df["period"] = pd.to_datetime(
    df["period"]
)

df["value"] = pd.to_numeric(
    df["value"],
    errors="coerce"
)

df = (
    df
    .sort_values("period")
    .dropna(subset=["value"])
    .set_index("period")
)

print("\nData preprocessing completed.")

print(
    "Total observations:",
    len(df)
)


# ==================================================
# 4. CREATE ISOLATION FOREST MODEL
# ==================================================

print("\nCreating Isolation Forest model...")

isolation_model = IsolationForest(
    n_estimators=100,
    contamination=0.02,
    random_state=42
)


# ==================================================
# 5. TRAIN MODEL AND DETECT ANOMALIES
# ==================================================

print("\nDetecting anomalies...")

df["anomaly"] = (
    isolation_model.fit_predict(
        df[["value"]]
    )
)


# ==================================================
# 6. CALCULATE ANOMALY SCORES
# ==================================================

df["anomaly_score"] = (
    isolation_model.decision_function(
        df[["value"]]
    )
)


# ==================================================
# 7. EXTRACT ANOMALIES
# ==================================================

anomalies = df[
    df["anomaly"] == -1
].copy()

normal_count = (
    df["anomaly"] == 1
).sum()

anomaly_count = len(
    anomalies
)

anomaly_percentage = (
    anomaly_count
    / len(df)
    * 100
)


# ==================================================
# 8. DISPLAY SUMMARY
# ==================================================

print("\n" + "=" * 60)

print(
    "ANOMALY DETECTION SUMMARY"
)

print("=" * 60)

print(
    "Total observations:",
    len(df)
)

print(
    "Normal observations:",
    normal_count
)

print(
    "Anomalies detected:",
    anomaly_count
)

print(
    "Anomaly percentage:",
    round(
        anomaly_percentage,
        2
    ),
    "%"
)


# ==================================================
# 9. DISPLAY DETECTED ANOMALIES
# ==================================================

print("\nFirst 20 detected anomalies:")

print(
    anomalies[
        [
            "value",
            "anomaly_score"
        ]
    ].head(20)
)


# ==================================================
# 10. IDENTIFY SUDDEN DEMAND DROPS
# ==================================================

df["demand_change"] = (
    df["value"].diff()
)

df["demand_change_pct"] = (
    df["value"].pct_change()
    * 100
)

# Potential outage-like events:
# anomalous points with negative demand change

potential_outages = df[
    (df["anomaly"] == -1)
    &
    (df["demand_change"] < 0)
].copy()

print("\n" + "=" * 60)

print(
    "POTENTIAL OUTAGE-LIKE EVENTS"
)

print("=" * 60)

print(
    "Potential outage-like events:",
    len(potential_outages)
)

print(
    potential_outages[
        [
            "value",
            "demand_change",
            "demand_change_pct",
            "anomaly_score"
        ]
    ].head(20)
)


# ==================================================
# 11. SAVE ISOLATION FOREST MODEL
# ==================================================

model_path = os.path.join(
    MODEL_DIR,
    "isolation_forest_model.pkl"
)

joblib.dump(
    isolation_model,
    model_path
)

print("\nIsolation Forest model saved:")

print(model_path)


# ==================================================
# 12. SAVE COMPLETE ANOMALY RESULTS
# ==================================================

full_results_path = os.path.join(
    RESULTS_DIR,
    "anomaly_detection_results.csv"
)

df.to_csv(
    full_results_path
)

print("\nComplete anomaly results saved:")

print(full_results_path)


# ==================================================
# 13. SAVE DETECTED ANOMALIES
# ==================================================

anomalies_path = os.path.join(
    RESULTS_DIR,
    "detected_anomalies.csv"
)

anomalies.to_csv(
    anomalies_path
)

print("\nDetected anomalies saved:")

print(anomalies_path)


# ==================================================
# 14. SAVE POTENTIAL OUTAGE EVENTS
# ==================================================

outages_path = os.path.join(
    RESULTS_DIR,
    "potential_outage_events.csv"
)

potential_outages.to_csv(
    outages_path
)

print("\nPotential outage-like events saved:")

print(outages_path)


# ==================================================
# 15. SAVE ANOMALY SUMMARY
# ==================================================

summary = pd.DataFrame({
    "Metric": [
        "Total Observations",
        "Normal Observations",
        "Detected Anomalies",
        "Anomaly Percentage",
        "Potential Outage-like Events"
    ],

    "Value": [
        len(df),
        normal_count,
        anomaly_count,
        round(
            anomaly_percentage,
            2
        ),
        len(
            potential_outages
        )
    ]
})

summary_path = os.path.join(
    RESULTS_DIR,
    "anomaly_summary.csv"
)

summary.to_csv(
    summary_path,
    index=False
)

print("\nAnomaly summary saved:")

print(summary_path)


# ==================================================
# COMPLETE
# ==================================================

print("\n" + "=" * 60)

print(
    "ANOMALY DETECTION PIPELINE COMPLETED SUCCESSFULLY"
)

print("=" * 60)