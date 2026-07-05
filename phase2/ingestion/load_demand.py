import pandas as pd
from io import StringIO


def load_demand(conn, file_path):
    print("Loading EIA demand data...")

    df = pd.read_csv(file_path)

    df.columns = [
        "period",
        "respondent",
        "respondent_name",
        "type",
        "type_name",
        "value",
        "value_units"
    ]

    df["period"] = pd.to_datetime(
        df["period"],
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
        COPY eia_demand (
            period,
            respondent,
            respondent_name,
            type,
            type_name,
            value,
            value_units
        )
        FROM STDIN
        WITH (FORMAT CSV, NULL '\\N')
        """,
        buffer
    )

    conn.commit()
    rows = len(df)
    cursor.close()

    print(f"EIA loaded: {rows} rows")
    return rows