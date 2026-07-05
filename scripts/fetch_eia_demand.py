import os
import json
import requests
DATA_DIR = os.path.join(
    os.path.dirname(os.path.dirname(__file__)),
    "data",
    "raw"
)
API_KEY = os.environ.get("EIA_API_KEY")
def fetch_eia_demand():
    print("Fetching EIA Electricity Demand Data...")
    os.makedirs(DATA_DIR, exist_ok=True)
    if not API_KEY:
        print("Error: EIA_API_KEY is not set.")
        return
    url = (
        "https://api.eia.gov/v2/"
        "electricity/rto/region-data/data/"
    )
    params = {
        "api_key": API_KEY,
        "frequency": "hourly",
        "data[0]": "value",
        "facets[respondent][]": "MISO",
        "start": "2022-01-01T00",
        "end": "2022-12-31T23",
        "sort[0][column]": "period",
        "sort[0][direction]": "asc",
        "offset": 0,
        "length": 5000
    }
    try:
        response = requests.get(
            url,
            params=params,
            timeout=120
        )
        if response.status_code == 200:
            data = response.json()
            output_file = os.path.join(
                DATA_DIR,
                "eia_miso_demand.json"
            )
            with open(output_file, "w") as file:
                json.dump(data, file, indent=4)
            print(
                "EIA electricity data downloaded successfully."
            )
            print(
                "Data saved to:",
                output_file
            )
            records = (
                data
                .get("response", {})
                .get("data", [])
            )
            print(
                "Records downloaded:",
                len(records)
            )
        else:
            print("EIA download failed.")
            print(
                "Status code:",
                response.status_code
            )
            print(
                "Response:",
                response.text[:1000]
            )
    except requests.exceptions.RequestException as error:
        print("Error connecting to EIA API:")
        print(error)
if __name__ == "__main__":
    fetch_eia_demand()
