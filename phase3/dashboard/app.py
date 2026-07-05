import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from dashboard_utils import (
    load_all_data,
    create_complete_model_comparison,
    get_best_model,
    get_peak_hour,
    get_hourly_demand
)


st.set_page_config(
    page_title="Energy Consumption Dashboard",
    page_icon="⚡",
    layout="wide"
)


@st.cache_data
def load_dashboard_data():
    return load_all_data()


data = load_dashboard_data()

anomaly_results = data["anomaly_results"]
anomaly_summary = data["anomaly_summary"]
arima_metrics = data["arima_metrics"]
arima_predictions = data["arima_predictions"]
detected_anomalies = data["detected_anomalies"]
lstm_metrics = data["lstm_metrics"]
lstm_predictions = data["lstm_predictions"]
lstm_history = data["lstm_history"]
outage_events = data["outage_events"]


model_comparison = create_complete_model_comparison(
    arima_metrics,
    lstm_metrics
)

best_model = get_best_model(model_comparison)

peak_hour, peak_value = get_peak_hour(
    anomaly_results
)


st.sidebar.title("⚡ Energy Dashboard")

page = st.sidebar.radio(
    "Navigation",
    [
        "Overview",
        "Consumption Trends",
        "Forecast Analysis",
        "Model Evaluation",
        "Anomaly Detection",
        "Peak Demand Analysis",
        "Recommendations"
    ]
)


if page == "Overview":

    st.title(
        "Energy Consumption Analysis of Green Power"
    )

    st.write(
        """
        This dashboard presents energy demand analysis,
        short-term forecasting results, anomaly detection,
        potential outage events, peak-demand analysis,
        and operational recommendations.
        """
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Observations",
        f"{len(anomaly_results):,}"
    )

    col2.metric(
        "Detected Anomalies",
        f"{len(detected_anomalies):,}"
    )

    col3.metric(
        "Potential Outage Events",
        f"{len(outage_events):,}"
    )

    col4.metric(
        "Best Forecast Model",
        best_model["Model"]
    )

    st.subheader("Model Performance Summary")

    st.dataframe(
        model_comparison,
        width="stretch"
    )

    fig = px.bar(
        model_comparison,
        x="Model",
        y="RMSE",
        title="RMSE Comparison of Forecasting Models",
        text_auto=".2f"
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )


elif page == "Consumption Trends":

    st.title("Consumption Trends")

    trend_data = anomaly_results.sort_values(
        "period"
    )

    fig = px.line(
        trend_data,
        x="period",
        y="value",
        title="Energy Demand Over Time",
        labels={
            "period": "Time",
            "value": "Demand (MWh)"
        }
    )

    st.plotly_chart(
        fig,
       width="stretch"
    )

    st.subheader("Demand Statistics")

    st.dataframe(
        trend_data["value"]
        .describe()
        .to_frame("Demand"),
        width="stretch"
    )


elif page == "Forecast Analysis":

    st.title("Forecast vs Actual Demand")

    forecast_option = st.selectbox(
        "Select Forecasting Model",
        ["ARIMA", "LSTM"]
    )

    if forecast_option == "ARIMA":

        fig = go.Figure()

        fig.add_trace(
            go.Scatter(
                x=arima_predictions["period"],
                y=arima_predictions["actual"],
                mode="lines",
                name="Actual"
            )
        )

        fig.add_trace(
            go.Scatter(
                x=arima_predictions["period"],
                y=arima_predictions["arima_prediction"],
                mode="lines",
                name="ARIMA Prediction"
            )
        )

        fig.update_layout(
            title="ARIMA Forecast vs Actual Demand",
            xaxis_title="Time",
            yaxis_title="Demand"
        )

    else:

        fig = go.Figure()

        fig.add_trace(
            go.Scatter(
                x=lstm_predictions["period"],
                y=lstm_predictions["actual"],
                mode="lines",
                name="Actual"
            )
        )

        fig.add_trace(
            go.Scatter(
                x=lstm_predictions["period"],
                y=lstm_predictions["lstm_prediction"],
                mode="lines",
                name="LSTM Prediction"
            )
        )

        fig.update_layout(
            title="LSTM Forecast vs Actual Demand",
            xaxis_title="Time",
            yaxis_title="Demand"
        )

    st.plotly_chart(
        fig,
        width="stretch"
    )


elif page == "Model Evaluation":

    st.title("Forecasting Model Evaluation")

    st.subheader("Performance Metrics")

    st.dataframe(
        model_comparison,
        width="stretch"
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Best Model",
        best_model["Model"]
    )

    col2.metric(
        "Best MAE",
        f"{best_model['MAE']:.2f}"
    )

    col3.metric(
        "Best RMSE",
        f"{best_model['RMSE']:.2f}"
    )

    fig_mae = px.bar(
        model_comparison,
        x="Model",
        y="MAE",
        title="MAE Comparison",
        text_auto=".2f"
    )

    st.plotly_chart(
        fig_mae,
        width="stretch"
    )

    fig_rmse = px.bar(
        model_comparison,
        x="Model",
        y="RMSE",
        title="RMSE Comparison",
        text_auto=".2f"
    )

    st.plotly_chart(
        fig_rmse,
        width="stretch"
    )

    st.subheader("LSTM Training History")

    history = lstm_history.copy()
    history["epoch"] = range(
        1,
        len(history) + 1
    )

    fig_history = go.Figure()

    fig_history.add_trace(
        go.Scatter(
            x=history["epoch"],
            y=history["loss"],
            mode="lines",
            name="Training Loss"
        )
    )

    fig_history.add_trace(
        go.Scatter(
            x=history["epoch"],
            y=history["val_loss"],
            mode="lines",
            name="Validation Loss"
        )
    )

    fig_history.update_layout(
        title="LSTM Training and Validation Loss",
        xaxis_title="Epoch",
        yaxis_title="Loss"
    )

    st.plotly_chart(
        fig_history,
        width="stretch"
    )


elif page == "Anomaly Detection":

    st.title("Anomaly Detection")

    st.write(
        f"Detected anomalies: {len(detected_anomalies)}"
    )

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=anomaly_results["period"],
            y=anomaly_results["value"],
            mode="lines",
            name="Demand"
        )
    )

    fig.add_trace(
        go.Scatter(
            x=detected_anomalies["period"],
            y=detected_anomalies["value"],
            mode="markers",
            name="Detected Anomaly",
            marker=dict(size=8)
        )
    )

    fig.update_layout(
        title="Energy Demand with Detected Anomalies",
        xaxis_title="Time",
        yaxis_title="Demand"
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )

    st.subheader("Potential Outage Events")

    st.dataframe(
        outage_events[
            [
                "period",
                "value",
                "demand_change",
                "demand_change_pct",
                "anomaly_score"
            ]
        ],
       width="stretch"
    )


elif page == "Peak Demand Analysis":

    st.title("Peak Demand Analysis")

    hourly_demand = get_hourly_demand(
        anomaly_results
    )

    col1, col2 = st.columns(2)

    col1.metric(
        "Peak Demand Hour",
        f"{peak_hour}:00"
    )

    col2.metric(
        "Average Demand at Peak Hour",
        f"{peak_value:,.2f} MWh"
    )

    fig = px.bar(
        hourly_demand,
        x="hour",
        y="value",
        title="Average Demand by Hour",
        labels={
            "hour": "Hour of Day",
            "value": "Average Demand (MWh)"
        }
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )


elif page == "Recommendations":

    st.title("Operational Recommendations")

    st.subheader("1. Peak Load Management")

    st.write(
        f"""
        The hourly analysis identifies hour {peak_hour}:00
        as the highest average-demand period in the analyzed
        dataset. Flexible energy-intensive operations should
        be reviewed for possible rescheduling outside peak
        periods.
        """
    )

    st.subheader("2. Load Shifting")

    st.write(
        """
        Shift controllable and non-critical loads toward
        lower-demand hours where operational constraints
        permit. This can reduce stress during high-demand
        periods.
        """
    )

    st.subheader("3. Forecast-Based Scheduling")

    st.write(
        f"""
        Among the evaluated models, {best_model['Model']}
        achieved the lowest RMSE. Short-term forecasts can
        support scheduling and proactive demand planning.
        """
    )

    st.subheader("4. Anomaly Monitoring")

    st.write(
        """
        Detected anomalies should be reviewed with operational
        logs and system context. Sudden demand changes can
        indicate unusual consumption behaviour, data-quality
        issues, or possible service interruptions.
        """
    )

    st.subheader("5. Model Monitoring")

    st.write(
        """
        Forecast accuracy should be evaluated regularly.
        Retraining should be considered when prediction error
        increases or when consumption patterns change.
        """
    )