# ==================================================
# ARIMA ENERGY DEMAND FORECASTING
# ==================================================

# ==================================================
# LSTM ENERGY DEMAND FORECASTING
# ==================================================

import os
import numpy as np
import pandas as pd

from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics import mean_absolute_error
from sklearn.metrics import mean_squared_error

from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense
from tensorflow.keras.callbacks import EarlyStopping


# ==================================================
# 1. DEFINE PROJECT PATHS
# ==================================================

# Current file:
# phase3/modeling/lstm_model.py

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
print("LSTM ENERGY DEMAND FORECASTING")
print("=" * 60)

print("\nLoading dataset...")

df = pd.read_csv(DATA_PATH)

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
print("Total observations:", len(target))


# ==================================================
# 4. CHRONOLOGICAL TRAIN-TEST SPLIT
# ==================================================

split_index = int(
    len(target) * 0.8
)

train_values = target.iloc[
    :split_index
].values.reshape(-1, 1)

test_values = target.iloc[
    split_index:
].values.reshape(-1, 1)

test_index = target.iloc[
    split_index:
].index

print("\nTRAIN-TEST SPLIT")
print("Training records:", len(train_values))
print("Testing records:", len(test_values))


# ==================================================
# 5. NORMALIZE DATA
# ==================================================

scaler = MinMaxScaler(
    feature_range=(0, 1)
)

# Fit only on training data to avoid data leakage
scaled_train = scaler.fit_transform(
    train_values
)

scaled_test = scaler.transform(
    test_values
)

print("\nData normalization completed.")


# ==================================================
# 6. CREATE SEQUENCES
# ==================================================

TIME_STEPS = 24


def create_sequences(data, time_steps):

    X = []
    y = []

    for i in range(
        time_steps,
        len(data)
    ):

        X.append(
            data[
                i - time_steps:i,
                0
            ]
        )

        y.append(
            data[i, 0]
        )

    return (
        np.array(X),
        np.array(y)
    )


# Training sequences
X_train, y_train = create_sequences(
    scaled_train,
    TIME_STEPS
)


# For test sequences, include the last 24
# training values as context
test_context = np.vstack([
    scaled_train[-TIME_STEPS:],
    scaled_test
])

X_test, y_test = create_sequences(
    test_context,
    TIME_STEPS
)


# Reshape for LSTM:
# samples, time steps, features

X_train = X_train.reshape(
    X_train.shape[0],
    X_train.shape[1],
    1
)

X_test = X_test.reshape(
    X_test.shape[0],
    X_test.shape[1],
    1
)

print("\nLSTM sequences created.")

print(
    "X_train shape:",
    X_train.shape
)

print(
    "y_train shape:",
    y_train.shape
)

print(
    "X_test shape:",
    X_test.shape
)

print(
    "y_test shape:",
    y_test.shape
)


# ==================================================
# 7. BUILD LSTM MODEL
# ==================================================

model = Sequential()

model.add(
    LSTM(
        units=50,
        return_sequences=True,
        input_shape=(
            TIME_STEPS,
            1
        )
    )
)

model.add(
    LSTM(
        units=50
    )
)

model.add(
    Dense(
        units=1
    )
)


# ==================================================
# 8. COMPILE MODEL
# ==================================================

model.compile(
    optimizer="adam",
    loss="mean_squared_error"
)

print("\nLSTM model created successfully.")

model.summary()


# ==================================================
# 9. EARLY STOPPING
# ==================================================

early_stopping = EarlyStopping(
    monitor="val_loss",
    patience=5,
    restore_best_weights=True
)


# ==================================================
# 10. TRAIN LSTM MODEL
# ==================================================

print("\nTraining LSTM model...")

history = model.fit(
    X_train,
    y_train,
    epochs=50,
    batch_size=32,
    validation_split=0.1,
    callbacks=[
        early_stopping
    ],
    shuffle=False,
    verbose=1
)

print("\nLSTM model training completed.")


# ==================================================
# 11. GENERATE PREDICTIONS
# ==================================================

print("\nGenerating LSTM predictions...")

lstm_predictions_scaled = model.predict(
    X_test,
    verbose=0
)


# ==================================================
# 12. INVERSE TRANSFORM
# ==================================================

lstm_predictions = scaler.inverse_transform(
    lstm_predictions_scaled
).flatten()

y_test_actual = scaler.inverse_transform(
    y_test.reshape(-1, 1)
).flatten()

print(
    "Predictions generated:",
    len(lstm_predictions)
)


# ==================================================
# 13. EVALUATE LSTM MODEL
# ==================================================

lstm_mae = mean_absolute_error(
    y_test_actual,
    lstm_predictions
)

lstm_rmse = np.sqrt(
    mean_squared_error(
        y_test_actual,
        lstm_predictions
    )
)

print("\nLSTM RESULTS")

print(
    "LSTM MAE:",
    lstm_mae
)

print(
    "LSTM RMSE:",
    lstm_rmse
)


# ==================================================
# 14. SAVE LSTM MODEL
# ==================================================

model_path = os.path.join(
    MODEL_DIR,
    "lstm_model.keras"
)

model.save(
    model_path
)

print("\nLSTM model saved successfully:")
print(model_path)


# ==================================================
# 15. SAVE PREDICTIONS
# ==================================================

prediction_results = pd.DataFrame({
    "period": test_index,
    "actual": y_test_actual,
    "lstm_prediction": lstm_predictions
})

prediction_path = os.path.join(
    RESULTS_DIR,
    "lstm_predictions.csv"
)

prediction_results.to_csv(
    prediction_path,
    index=False
)

print("\nLSTM predictions saved:")
print(prediction_path)


# ==================================================
# 16. SAVE LSTM METRICS
# ==================================================

metrics = pd.DataFrame({
    "Model": [
        "LSTM"
    ],

    "MAE": [
        lstm_mae
    ],

    "RMSE": [
        lstm_rmse
    ]
})

metrics_path = os.path.join(
    RESULTS_DIR,
    "lstm_metrics.csv"
)

metrics.to_csv(
    metrics_path,
    index=False
)

print("\nLSTM metrics saved:")
print(metrics_path)


# ==================================================
# 17. SAVE TRAINING HISTORY
# ==================================================

history_df = pd.DataFrame(
    history.history
)

history_path = os.path.join(
    RESULTS_DIR,
    "lstm_training_history.csv"
)

history_df.to_csv(
    history_path,
    index=False
)

print("\nTraining history saved:")
print(history_path)


# ==================================================
# COMPLETE
# ==================================================

print("\n" + "=" * 60)

print(
    "LSTM FORECASTING PIPELINE COMPLETED SUCCESSFULLY"
)

print("=" * 60)