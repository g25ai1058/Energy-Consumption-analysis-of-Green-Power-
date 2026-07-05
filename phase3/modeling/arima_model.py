# ==================================================
# ARIMA ENERGY DEMAND FORECASTING
# ==================================================

import os
import joblib
import numpy as np
import pandas as pd

from statsmodels.tsa.arima.model import ARIMA
from sklearn.metrics import mean_absolute_error
from sklearn.metrics import mean_squared_error


# ==================================================
# 1. DEFINE PROJECT PATHS
# ==================================================

# Current file:
# phase3/modeling/arima_model.py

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
print("ARIMA ENERGY DEMAND FORECASTING")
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

target = df["value"]

print("\nTime series prepared successfully.")

print(
    "Total observations:",
    len(target)
)


# ==================================================
# 4. TRAIN-TEST SPLIT
# ==================================================

split_index = int(
    len(target) * 0.8
)

train = target.iloc[
    :split_index
]

test = target.iloc[
    split_index:
]

print("\nTRAIN-TEST SPLIT")

print(
    "Training records:",
    len(train)
)

print(
    "Testing records:",
    len(test)
)


# ==================================================
# 5. BASELINE FORECAST
# ==================================================

print("\nCreating baseline forecast...")

baseline_predictions = np.repeat(
    train.iloc[-1],
    len(test)
)

baseline_mae = mean_absolute_error(
    test,
    baseline_predictions
)

baseline_rmse = np.sqrt(
    mean_squared_error(
        test,
        baseline_predictions
    )
)

print("\nBASELINE RESULTS")

print(
    "Baseline MAE:",
    baseline_mae
)

print(
    "Baseline RMSE:",
    baseline_rmse
)


# ==================================================
# 6. TRAIN ARIMA MODEL
# ==================================================

print("\nTraining ARIMA(5,1,0) model...")

model = ARIMA(
    train,
    order=(5, 1, 0)
)

arima_model = model.fit()

print(
    "ARIMA model trained successfully."
)


# ==================================================
# 7. GENERATE ARIMA PREDICTIONS
# ==================================================

print("\nGenerating ARIMA predictions...")

arima_predictions = arima_model.forecast(
    steps=len(test)
)

print(
    "Predictions generated:",
    len(arima_predictions)
)


# ==================================================
# 8. EVALUATE ARIMA MODEL
# ==================================================

arima_mae = mean_absolute_error(
    test,
    arima_predictions
)

arima_rmse = np.sqrt(
    mean_squared_error(
        test,
        arima_predictions
    )
)

print("\nARIMA RESULTS")

print(
    "ARIMA MAE:",
    arima_mae
)

print(
    "ARIMA RMSE:",
    arima_rmse
)


# ==================================================
# 9. COMPARE BASELINE AND ARIMA
# ==================================================

comparison = pd.DataFrame({
    "Model": [
        "Baseline",
        "ARIMA"
    ],

    "MAE": [
        baseline_mae,
        arima_mae
    ],

    "RMSE": [
        baseline_rmse,
        arima_rmse
    ]
})

print("\nMODEL COMPARISON")

print(
    comparison.to_string(
        index=False
    )
)


# ==================================================
# 10. SAVE ARIMA MODEL
# ==================================================

model_path = os.path.join(
    MODEL_DIR,
    "arima_model.pkl"
)

joblib.dump(
    arima_model,
    model_path
)

print(
    "\nARIMA model saved successfully:"
)

print(model_path)


# ==================================================
# 11. SAVE PREDICTIONS
# ==================================================

prediction_results = pd.DataFrame({
    "actual": test.values,

    "baseline_prediction":
        baseline_predictions,

    "arima_prediction":
        np.asarray(arima_predictions)
})

prediction_results.index = test.index

prediction_results.index.name = "period"

prediction_path = os.path.join(
    RESULTS_DIR,
    "arima_predictions.csv"
)

prediction_results.to_csv(
    prediction_path
)

print(
    "\nPrediction results saved:"
)

print(prediction_path)


# ==================================================
# 12. SAVE MODEL METRICS
# ==================================================

metrics_path = os.path.join(
    RESULTS_DIR,
    "arima_metrics.csv"
)

comparison.to_csv(
    metrics_path,
    index=False
)

print(
    "\nModel metrics saved:"
)

print(metrics_path)


# ==================================================
# COMPLETE
# ==================================================

print("\n" + "=" * 60)

print(
    "ARIMA FORECASTING PIPELINE COMPLETED SUCCESSFULLY"
)

print("=" * 60)