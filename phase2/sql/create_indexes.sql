CREATE INDEX IF NOT EXISTS idx_uci_timestamp
ON uci_energy(timestamp);

CREATE INDEX IF NOT EXISTS idx_scada_datetime
ON scada_wind(date_time);

CREATE INDEX IF NOT EXISTS idx_nrel_timestamp
ON nrel_solar(timestamp);

CREATE INDEX IF NOT EXISTS idx_noaa_date
ON noaa_weather(date);

CREATE INDEX IF NOT EXISTS idx_openmeteo_time
ON openmeteo_weather(time);

CREATE INDEX IF NOT EXISTS idx_eia_period
ON eia_demand(period);
