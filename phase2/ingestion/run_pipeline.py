from db_connection import get_connection

from load_household import load_household
from load_scada import load_scada
from load_solar import load_solar
from load_noaa import load_noaa
from load_openmeteo import load_openmeteo
from load_demand import load_demand


def record_log(conn, file_name, rows_loaded, status):
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO ingestion_log
        (file_name, rows_loaded, status)
        VALUES (%s, %s, %s)
        """,
        (file_name, rows_loaded, status)
    )

    conn.commit()
    cursor.close()


def run_loader(conn, loader, file_path, file_name):
    try:
        rows = loader(conn, file_path)

        record_log(
            conn,
            file_name,
            rows,
            "SUCCESS"
        )

        print(f"{file_name}: SUCCESS")

    except Exception as error:
        conn.rollback()

        record_log(
            conn,
            file_name,
            0,
            "FAILED"
        )

        print(f"{file_name}: FAILED")
        print("Error:", error)


def main():

    print("=" * 60)
    print("GREEN POWER DATA INGESTION PIPELINE")
    print("=" * 60)

    conn = get_connection()

    print("Connected to greenpower_db")

    run_loader(
        conn,
        load_household,
        "../../data/cleaned/uci_cleaned.csv",
        "uci_cleaned.csv"
    )

    run_loader(
        conn,
        load_scada,
        "../../data/cleaned/scada_cleaned.csv",
        "scada_cleaned.csv"
    )

    run_loader(
        conn,
        load_solar,
        "../../data/cleaned/nrel_solar_cleaned.csv",
        "nrel_solar_cleaned.csv"
    )

    run_loader(
        conn,
        load_noaa,
        "../../data/cleaned/noaa_weather_cleaned.csv",
        "noaa_weather_cleaned.csv"
    )

    run_loader(
        conn,
        load_openmeteo,
        "../../data/cleaned/openmeteo_cleaned.csv",
        "openmeteo_cleaned.csv"
    )

    run_loader(
        conn,
        load_demand,
        "../../data/cleaned/eia_demand_cleaned.csv",
        "eia_demand_cleaned.csv"
    )

    conn.close()

    print("=" * 60)
    print("PIPELINE COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    main()