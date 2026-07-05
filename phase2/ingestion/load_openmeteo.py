import pandas as pd
from io import StringIO


def load_openmeteo(conn, file_path):
    print("Loading Open-Meteo data...")

    df = pd.read_csv(file_path)

    df.columns = [
        "time",
        "temperature_2m",
        "relative_humidity_2m",
        "wind_speed_10m"
    ]

    df["time"] = pd.to_datetime(
        df["time"],
        errors="coerce"
    )

    buffer = StringIO()

    df.to_csv(
        buffer,
        index=False,
        header=False,
        na_rep="\\N"
    )

    buffer.seek(0)

    cursor = conn.cursor()

    cursor.copy_expert(
        """
        COPY openmeteo_weather (
            time,
            temperature_2m,
            relative_humidity_2m,
            wind_speed_10m
        )
        FROM STDIN
        WITH (FORMAT CSV, NULL '\\N')
        """,
        buffer
    )

    conn.commit()
    rows = len(df)
    cursor.close()

    print(f"Open-Meteo loaded: {rows} rows")
    return rows