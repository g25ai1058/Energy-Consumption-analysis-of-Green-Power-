import os
import pandas as pd


def main():
    print("Starting feature engineering pipeline...")

    input_path = "../../data/cleaned/"
    output_path = "../../data/processed/"

    os.makedirs(output_path, exist_ok=True)

    # Load six cleaned datasets
    eia = pd.read_csv(input_path + "eia_demand_cleaned.csv")
    noaa = pd.read_csv(input_path + "noaa_weather_cleaned.csv")
    nrel = pd.read_csv(input_path + "nrel_solar_cleaned.csv")
    openmeteo = pd.read_csv(input_path + "openmeteo_cleaned.csv")
    scada = pd.read_csv(input_path + "scada_cleaned.csv")
    uci = pd.read_csv(input_path + "uci_cleaned.csv")

    print("All cleaned datasets loaded successfully.")

    print("EIA:", eia.shape)
    print("NOAA:", noaa.shape)
    print("NREL:", nrel.shape)
    print("Open-Meteo:", openmeteo.shape)
    print("SCADA:", scada.shape)
    print("UCI:", uci.shape)

    # Convert timestamp columns to datetime
    eia['period'] = pd.to_datetime(eia['period'])
    noaa['date'] = pd.to_datetime(noaa['date'])
    nrel['timestamp'] = pd.to_datetime(nrel['timestamp'])
    openmeteo['time'] = pd.to_datetime(openmeteo['time'])
    scada['Date/Time'] = pd.to_datetime(scada['Date/Time'])
    uci['timestamp'] = pd.to_datetime(uci['timestamp'])

    # Function to create time-based features
    def add_time_features(df, datetime_column):
        df = df.copy()

        df['year'] = df[datetime_column].dt.year
        df['month'] = df[datetime_column].dt.month
        df['day'] = df[datetime_column].dt.day
        df['hour'] = df[datetime_column].dt.hour
        df['day_of_week'] = df[datetime_column].dt.dayofweek
        df['is_weekend'] = (
            df['day_of_week'] >= 5
        ).astype(int)

        return df

    # Apply time features
    eia_features = add_time_features(eia, 'period')
    noaa_features = add_time_features(noaa, 'date')
    nrel_features = add_time_features(nrel, 'timestamp')
    openmeteo_features = add_time_features(openmeteo, 'time')
    scada_features = add_time_features(scada, 'Date/Time')
    uci_features = add_time_features(uci, 'timestamp')

    print("Time-based features created successfully.")

        # ==================================================
    # AGGREGATIONS
    # ==================================================

    # Ensure EIA value is numeric
    eia_features['value'] = pd.to_numeric(
        eia_features['value'],
        errors='coerce'
    )

    # EIA hourly aggregation
    eia_hourly = (
        eia_features
        .set_index('period')
        .resample('h')['value']
        .mean()
        .reset_index()
    )

    # EIA daily aggregation
    daily_eia = (
        eia_features
        .set_index('period')
        .resample('D')['value']
        .agg(['mean', 'max', 'min', 'sum'])
        .reset_index()
    )

    # UCI daily aggregation
    uci_daily = (
        uci_features
        .set_index('timestamp')
        .resample('D')['Global_active_power']
        .agg(['mean', 'max', 'min', 'sum'])
        .reset_index()
    )

    # SCADA daily aggregation
    scada_daily = (
        scada_features
        .set_index('Date/Time')
        .resample('D')['LV ActivePower (kW)']
        .agg(['mean', 'max', 'min', 'sum'])
        .reset_index()
    )

    # NREL daily aggregation
    nrel_daily = (
        nrel_features
        .set_index('timestamp')
        .resample('D')[
            ['GHI', 'DHI', 'DNI', 'Temperature']
        ]
        .agg(['mean', 'max', 'min'])
        .reset_index()
    )

    # Open-Meteo daily aggregation
    openmeteo_daily = (
        openmeteo_features
        .set_index('time')
        .resample('D')[
            [
                'temperature_2m',
                'relative_humidity_2m',
                'wind_speed_10m'
            ]
        ]
        .agg(['mean', 'max', 'min'])
        .reset_index()
    )

    # NOAA daily reshape
    noaa_daily = (
        noaa_features
        .pivot_table(
            index='date',
            columns='datatype',
            values='value',
            aggfunc='mean'
        )
        .reset_index()
    )

    print("Dataset aggregations completed successfully.")
        # ==================================================
    # PEAK LOAD STATISTICS
    # ==================================================

    # EIA daily peak statistics
    eia_peak_daily = (
        eia_features
        .set_index('period')
        .resample('D')['value']
        .agg(
            peak_load='max',
            average_load='mean',
            minimum_load='min'
        )
        .reset_index()
    )

    # EIA peak hour
    eia_peak_hour = (
        eia_features.loc[
            eia_features
            .groupby(eia_features['period'].dt.date)['value']
            .idxmax()
        ][['period', 'value']]
        .reset_index(drop=True)
        .rename(
            columns={
                'period': 'peak_timestamp',
                'value': 'peak_load'
            }
        )
    )

    # UCI daily peak statistics
    uci_peak_daily = (
        uci_features
        .set_index('timestamp')
        .resample('D')['Global_active_power']
        .agg(
            peak_load='max',
            average_load='mean',
            minimum_load='min'
        )
        .reset_index()
    )

    # UCI peak time
    uci_peak_time = (
        uci_features.loc[
            uci_features
            .groupby(uci_features['timestamp'].dt.date)[
                'Global_active_power'
            ]
            .idxmax()
        ][['timestamp', 'Global_active_power']]
        .reset_index(drop=True)
        .rename(
            columns={
                'timestamp': 'peak_timestamp',
                'Global_active_power': 'peak_load'
            }
        )
    )

    # SCADA daily peak statistics
    scada_peak_daily = (
        scada_features
        .set_index('Date/Time')
        .resample('D')['LV ActivePower (kW)']
        .agg(
            peak_power='max',
            average_power='mean',
            minimum_power='min'
        )
        .reset_index()
    )

    # SCADA peak time
    scada_peak_time = (
        scada_features.loc[
            scada_features
            .groupby(scada_features['Date/Time'].dt.date)[
                'LV ActivePower (kW)'
            ]
            .idxmax()
        ][['Date/Time', 'LV ActivePower (kW)']]
        .reset_index(drop=True)
        .rename(
            columns={
                'Date/Time': 'peak_timestamp',
                'LV ActivePower (kW)': 'peak_power'
            }
        )
    )

    print("Peak-load statistics completed successfully.")

        # ==================================================
    # LAG FEATURES
    # ==================================================

    # EIA lag features
    eia_features = (
        eia_features
        .sort_values('period')
        .reset_index(drop=True)
    )

    eia_features['lag_1h'] = eia_features['value'].shift(1)
    eia_features['lag_24h'] = eia_features['value'].shift(24)


    # UCI lag features
    uci_features = (
        uci_features
        .sort_values('timestamp')
        .reset_index(drop=True)
    )

    uci_features['lag_1min'] = (
        uci_features['Global_active_power'].shift(1)
    )

    uci_features['lag_24h'] = (
        uci_features['Global_active_power'].shift(1440)
    )


    # SCADA lag features
    scada_features = (
        scada_features
        .sort_values('Date/Time')
        .reset_index(drop=True)
    )

    scada_features['lag_10min'] = (
        scada_features['LV ActivePower (kW)'].shift(1)
    )

    scada_features['lag_24h'] = (
        scada_features['LV ActivePower (kW)'].shift(144)
    )


    # NREL lag features
    nrel_features = (
        nrel_features
        .sort_values('timestamp')
        .reset_index(drop=True)
    )

    nrel_features['GHI_lag_1h'] = (
        nrel_features['GHI'].shift(1)
    )

    nrel_features['GHI_lag_24h'] = (
        nrel_features['GHI'].shift(24)
    )

    nrel_features['DNI_lag_1h'] = (
        nrel_features['DNI'].shift(1)
    )

    nrel_features['DNI_lag_24h'] = (
        nrel_features['DNI'].shift(24)
    )

    print("Lag features created successfully.")

    # ==================================================
    # ROLLING FEATURES
    # ==================================================

    # EIA: 24 hourly observations = 24 hours
    eia_features['rolling_mean_24h'] = (
        eia_features['value']
        .rolling(window=24)
        .mean()
    )

    eia_features['rolling_std_24h'] = (
        eia_features['value']
        .rolling(window=24)
        .std()
    )


    # UCI: 1440 minute observations = 24 hours
    uci_features['rolling_mean_24h'] = (
        uci_features['Global_active_power']
        .rolling(window=1440)
        .mean()
    )

    uci_features['rolling_std_24h'] = (
        uci_features['Global_active_power']
        .rolling(window=1440)
        .std()
    )


    # SCADA: 144 ten-minute observations = 24 hours
    scada_features['rolling_mean_24h'] = (
        scada_features['LV ActivePower (kW)']
        .rolling(window=144)
        .mean()
    )

    scada_features['rolling_std_24h'] = (
        scada_features['LV ActivePower (kW)']
        .rolling(window=144)
        .std()
    )


    # NREL: 24 hourly observations = 24 hours
    nrel_features['GHI_rolling_mean_24h'] = (
        nrel_features['GHI']
        .rolling(window=24)
        .mean()
    )

    nrel_features['GHI_rolling_std_24h'] = (
        nrel_features['GHI']
        .rolling(window=24)
        .std()
    )

    nrel_features['DNI_rolling_mean_24h'] = (
        nrel_features['DNI']
        .rolling(window=24)
        .mean()
    )

    nrel_features['DNI_rolling_std_24h'] = (
        nrel_features['DNI']
        .rolling(window=24)
        .std()
    )

    print("Rolling features created successfully.")

        # ==================================================
    # CORRELATION ANALYSIS
    # ==================================================

    # NREL solar and temperature correlation
    nrel_correlation = nrel_features[
        ['GHI', 'DHI', 'DNI', 'Temperature']
    ].corr()

    print("\nNREL Correlation Matrix:")
    print(nrel_correlation)


    # SCADA wind speed and active power correlation
    scada_correlation = scada_features[
        [
            'Wind Speed (m/s)',
            'LV ActivePower (kW)'
        ]
    ].corr()

    print("\nSCADA Correlation Matrix:")
    print(scada_correlation)

    print("\nCorrelation analysis completed successfully.")
        # ==================================================
    # SAVE OUTPUTS
    # ==================================================

    # Main engineered datasets
    eia_features.to_csv(
        output_path + "eia_features.csv",
        index=False
    )

    nrel_features.to_csv(
        output_path + "nrel_features.csv",
        index=False
    )

    scada_features.to_csv(
        output_path + "scada_features.csv",
        index=False
    )

    uci_features.to_csv(
        output_path + "uci_features.csv",
        index=False
    )

    # Aggregated datasets
    eia_hourly.to_csv(
        output_path + "eia_hourly_features.csv",
        index=False
    )

    daily_eia.to_csv(
        output_path + "eia_daily_features.csv",
        index=False
    )

    openmeteo_daily.to_csv(
        output_path + "openmeteo_daily_features.csv",
        index=False
    )

    noaa_daily.to_csv(
        output_path + "noaa_daily_features.csv",
        index=False
    )

    # Peak statistics
    eia_peak_daily.to_csv(
        output_path + "eia_peak_daily.csv",
        index=False
    )

    eia_peak_hour.to_csv(
        output_path + "eia_peak_hour.csv",
        index=False
    )

    uci_peak_daily.to_csv(
        output_path + "uci_peak_daily.csv",
        index=False
    )

    uci_peak_time.to_csv(
        output_path + "uci_peak_time.csv",
        index=False
    )

    scada_peak_daily.to_csv(
        output_path + "scada_peak_daily.csv",
        index=False
    )

    scada_peak_time.to_csv(
        output_path + "scada_peak_time.csv",
        index=False
    )

    # Correlation matrices
    nrel_correlation.to_csv(
        output_path + "nrel_correlation.csv"
    )

    scada_correlation.to_csv(
        output_path + "scada_correlation.csv"
    )

    print("\nAll feature-engineering outputs saved successfully.")
if __name__ == "__main__":
     main()
   