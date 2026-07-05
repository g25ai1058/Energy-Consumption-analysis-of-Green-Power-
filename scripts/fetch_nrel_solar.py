import os
import requests

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data", "raw")
# Read API credentials from environment variables
API_KEY = os.environ.get("NREL_API_KEY")
EMAIL = os.environ.get("NREL_EMAIL")

def fetch_nrel_solar():
    print("Fetching NSRDB Solar Power Data...")
    os.makedirs(DATA_DIR, exist_ok=True)
    # Check API key and email
    if not API_KEY:
        print("Error: NREL_API_KEY environment variable is not set.")
        return
    if not EMAIL:
        print("Error: NREL_EMAIL environment variable is not set.")
        return
    # Example US target region:
    # Denver, Colorado
    latitude = 39.7392
    longitude = -104.9903
    # One-year data pull
    year = "2022"
    url = (
        "https://developer.nlr.gov/api/nsrdb/v2/solar/"
        "nsrdb-GOES-aggregated-v4-0-0-download.csv"
    )
    params = {
        "api_key": API_KEY,
        "wkt": f"POINT({longitude} {latitude})",
        "names": year,
        "leap_day": "false",
        "interval": "60",
        "utc": "true",
        "attributes": "ghi,dhi,dni,air_temperature,wind_speed",
        "email": EMAIL,
        "full_name": "Capstone Student",
        "affiliation": "IIT Jodhpur",
        "reason": "Academic Research",
        "mailing_list": "false"
    }
    try:
        response = requests.get(
            url,
            params=params,
            timeout=180
        )
        if response.status_code == 200:
            output_file = os.path.join(
                DATA_DIR,
                "nrel_solar_2022.csv"
            )
            with open(output_file, "wb") as file:
                file.write(response.content)
            print("NSRDB Solar dataset downloaded successfully.")
            print(f"Data saved to: {output_file}")
        else:
            print("Download failed.")
            print("Status code:", response.status_code)
            print("Response:", response.text[:1000])
    except requests.exceptions.RequestException as e:
        print("Error while connecting to NSRDB API:")
        print(e)
if __name__ == "__main__":   
    fetch_nrel_solar()
