import psycopg2

try:
    conn = psycopg2.connect(
        dbname="greenpower_db",
        user="postgres",
        password="GreenPower@2026",
        host="localhost",
        port="5432"
    )

    print("Connected successfully to greenpower_db!")

    conn.close()

except Exception as e:
    print("Connection failed.")
    print("Error:", e)
