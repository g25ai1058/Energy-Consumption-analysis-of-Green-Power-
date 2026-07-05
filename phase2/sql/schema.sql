CREATE TABLE IF NOT EXISTS uci_energy (
    Global_active_power REAL,
    Global_reactive_power REAL,
    Voltage REAL,
    Global_intensity REAL,
    Sub_metering_1 REAL,
    Sub_metering_2 REAL,
    Sub_metering_3 REAL,
    timestamp TEXT
);

CREATE TABLE IF NOT EXISTS scada_wind (
    date_time TEXT,
    lv_active_power_kw REAL,
    wind_speed_ms REAL,
    theoretical_power_curve_kwh REAL,
    wind_direction_degree REAL
);

CREATE TABLE IF NOT EXISTS nrel_solar (
    Year INTEGER,
    Month INTEGER,
    Day INTEGER,
    Hour INTEGER,
    Minute INTEGER,
    GHI INTEGER,
    DHI INTEGER,
    DNI INTEGER,
    Temperature REAL,
    Wind_Speed REAL,
    timestamp TEXT
);

CREATE TABLE IF NOT EXISTS noaa_weather (
    date TEXT,
    datatype TEXT,
    station TEXT,
    attributes TEXT,
    value REAL
);

CREATE TABLE IF NOT EXISTS openmeteo_weather (
    time TEXT,
    temperature_2m REAL,
    relative_humidity_2m INTEGER,
    wind_speed_10m REAL
);

CREATE TABLE IF NOT EXISTS eia_demand (
    period TEXT,
    respondent TEXT,
    respondent_name TEXT,
    type TEXT,
    type_name TEXT,
    value REAL,
    value_units TEXT
);
 

CREATE TABLE IF NOT EXISTS ingestion_log (
    id BIGSERIAL PRIMARY KEY,
    file_name TEXT NOT NULL,
    rows_loaded BIGINT DEFAULT 0,
    status VARCHAR(50) NOT NULL,
    load_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
