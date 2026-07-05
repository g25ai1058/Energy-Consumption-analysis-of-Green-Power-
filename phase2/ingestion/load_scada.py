import pandas as pd
from io import StringIO


def load_scada(conn, file_path):
    print("Loading SCADA wind data...")

    df = pd.read_csv(file_path)

    df.columns = [
        "date_time",
        "lv_active_power_kw",
        "wind_speed_ms",
        "theoretical_power_curve_kwh",
        "wind_direction_degree"
    ]

    df["date_time"] = pd.to_datetime(
        df["date_time"],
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
        COPY scada_wind (
            date_time,
            lv_active_power_kw,
            wind_speed_ms,
            theoretical_power_curve_kwh,
            wind_direction_degree
        )
        FROM STDIN
        WITH (FORMAT CSV, NULL '\\N')
        """,
        buffer
    )

    conn.commit()
    rows = len(df)
    cursor.close()

    print(f"SCADA loaded: {rows} rows")
    return rows