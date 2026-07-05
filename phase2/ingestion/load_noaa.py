import pandas as pd
from io import StringIO


def load_noaa(conn, file_path):
    print("Loading NOAA weather data...")

    df = pd.read_csv(file_path)

    df.columns = [
        "date",
        "datatype",
        "station",
        "attributes",
        "value"
    ]

    df["date"] = pd.to_datetime(
        df["date"],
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
        COPY noaa_weather (
            date,
            datatype,
            station,
            attributes,
            value
        )
        FROM STDIN
        WITH (FORMAT CSV, NULL '\\N')
        """,
        buffer
    )

    conn.commit()
    rows = len(df)
    cursor.close()

    print(f"NOAA loaded: {rows} rows")
    return rows