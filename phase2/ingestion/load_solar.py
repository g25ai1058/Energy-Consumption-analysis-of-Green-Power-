import pandas as pd
from io import StringIO


def load_solar(conn, file_path):
    print("Loading NREL solar data...")

    df = pd.read_csv(file_path)

    df.columns = [
        "year",
        "month",
        "day",
        "hour",
        "minute",
        "ghi",
        "dhi",
        "dni",
        "temperature",
        "wind_speed",
        "timestamp"
    ]

    df["timestamp"] = pd.to_datetime(
        df["timestamp"],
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
        COPY nrel_solar (
            year,
            month,
            day,
            hour,
            minute,
            ghi,
            dhi,
            dni,
            temperature,
            wind_speed,
            timestamp
        )
        FROM STDIN
        WITH (FORMAT CSV, NULL '\\N')
        """,
        buffer
    )

    conn.commit()
    rows = len(df)
    cursor.close()

    print(f"NREL loaded: {rows} rows")
    return rows