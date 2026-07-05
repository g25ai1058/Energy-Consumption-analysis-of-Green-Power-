from pathlib import Path
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]
RESULTS_DIR = PROJECT_ROOT / "phase3" / "results"


def load_csv(filename):
    file_path = RESULTS_DIR / filename

    if not file_path.exists():
        raise FileNotFoundError(
            f"Required file not found: {file_path}"
        )

    return pd.read_csv(file_path)


def load_all_data():
    data = {
        "anomaly_results": load_csv(
            "anomaly_detection_results.csv"
        ),
        "anomaly_summary": load_csv(
            "anomaly_summary.csv"
        ),
        "arima_metrics": load_csv(
            "arima_metrics.csv"
        ),
        "arima_predictions": load_csv(
            "arima_predictions.csv"
        ),
        "detected_anomalies": load_csv(
            "detected_anomalies.csv"
        ),
        "lstm_metrics": load_csv(
            "lstm_metrics.csv"
        ),
        "lstm_predictions": load_csv(
            "lstm_predictions.csv"
        ),
        "lstm_history": load_csv(
            "lstm_training_history.csv"
        ),
        "model_comparison": load_csv(
            "model_comparison.csv"
        ),
        "outage_events": load_csv(
            "potential_outage_events.csv"
        ),
    }

    date_dataframes = [
        "anomaly_results",
        "arima_predictions",
        "detected_anomalies",
        "lstm_predictions",
        "outage_events",
    ]

    for name in date_dataframes:
        if "period" in data[name].columns:
            data[name]["period"] = pd.to_datetime(
                data[name]["period"],
                errors="coerce"
            )

    return data


def create_complete_model_comparison(
    arima_metrics,
    lstm_metrics
):
    comparison = pd.concat(
        [
            arima_metrics,
            lstm_metrics
        ],
        ignore_index=True
    )

    comparison = comparison.drop_duplicates(
        subset=["Model"],
        keep="last"
    )

    return comparison


def get_best_model(model_comparison):
    best_row = model_comparison.loc[
        model_comparison["RMSE"].idxmin()
    ]

    return {
        "Model": best_row["Model"],
        "MAE": float(best_row["MAE"]),
        "RMSE": float(best_row["RMSE"])
    }


def get_peak_hour(anomaly_results):
    hourly_demand = (
        anomaly_results
        .groupby("hour")["value"]
        .mean()
        .reset_index()
    )

    peak_row = hourly_demand.loc[
        hourly_demand["value"].idxmax()
    ]

    return int(peak_row["hour"]), float(peak_row["value"])


def get_hourly_demand(anomaly_results):
    return (
        anomaly_results
        .groupby("hour")["value"]
        .mean()
        .reset_index()
        .sort_values("hour")
    )