import os
import requests
import json

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'raw')

def fetch_openmeteo():
    print("Fetching Open-Meteo Historical Weather Data...")
    os.makedirs(DATA_DIR, exist_ok=True)
    
    # Example for Paris, matching the UCI dataset location roughly
    url = "https://archive-api.open-meteo.com/v1/archive?latitude=48.8534&longitude=2.3488&start_date=2006-12-01&end_date=2010-11-30&hourly=temperature_2m,relative_humidity_2m,wind_speed_10m"
    
    try:
        response = requests.get(url)
        response.raise_for_status()
        
        output_file = os.path.join(DATA_DIR, 'open_meteo_weather.json')
        with open(output_file, 'w') as f:
            json.dump(response.json(), f)
            
        print(f"Data saved to {output_file}")
    except requests.exceptions.RequestException as e:
        print(f"Error fetching Open-Meteo data: {e}")

if __name__ == "__main__":
    fetch_openmeteo()
    