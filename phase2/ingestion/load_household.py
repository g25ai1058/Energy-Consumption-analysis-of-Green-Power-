import pandas as pd
from io import StringIO


def load_household(conn, file_path):
    print("Loading UCI household data...")

    df = pd.read_csv(file_path)

    df.columns = [
        "global_active_power",
        "global_reactive_power",
        "voltage",
        "global_intensity",
        "sub_metering_1",
        "sub_metering_2",
        "sub_metering_3",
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
        COPY uci_energy (
            global_active_power,
            global_reactive_power,
            voltage,
            global_intensity,
            sub_metering_1,
            sub_metering_2,
            sub_metering_3,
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

    print(f"UCI loaded: {rows} rows")
    return rows