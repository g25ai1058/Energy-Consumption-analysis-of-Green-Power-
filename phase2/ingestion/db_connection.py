import os
import psycopg2


def get_connection():
    conn = psycopg2.connect(
        dbname="greenpower_db",
        user="postgres",
        password=os.environ["GreenPower@2026"],
        host="127.0.0.1",
        port="5432"
    )

    return conn