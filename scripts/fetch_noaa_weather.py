import os
import json
import requests

DATA_DIR = os.path.join(
    os.path.dirname(os.path.dirname(__file__)),
    "data",
    "raw"
)
API_KEY = os.environ.get("NOAA_API_KEY")
def fetch_noaa_weather():
    print("Fetching NOAA Climate Data...")
    os.makedirs(DATA_DIR, exist_ok=True)
    # Check API token
    if not API_KEY:
        print("Error: NOAA_API_KEY is not set.")
        return
    # NOAA Climate Data Online API
    url = "https://www.ncdc.noaa.gov/cdo-web/api/v2/data"
    headers = {
        "token": API_KEY
    }
    params = {
        "datasetid": "GHCND",
        "stationid": "GHCND:USW00094728",
        "startdate": "2022-01-01",
        "enddate": "2022-01-31",
        "units": "metric",
        "limit": 1000
    }
    try:
        response = requests.get(
            url,
            headers=headers,
            params=params,
            timeout=60
        )
        if response.status_code == 200:
            data = response.json()
            output_file = os.path.join(
                DATA_DIR,
                "noaa_weather.json"
            )
            with open(output_file, "w") as file:
                json.dump(data, file, indent=4)
            print("NOAA weather data downloaded successfully.")
            print("Data saved to:", output_file)
            if "results" in data:
                print("Records downloaded:", len(data["results"]))
        else:
            print("NOAA download failed.")
            print("Status code:", response.status_code)
            print("Response:", response.text)
    except requests.exceptions.RequestException as error:
        print("Error connecting to NOAA API:")
        print(error)

if __name__ == "__main__":
        fetch_noaa_weather()

