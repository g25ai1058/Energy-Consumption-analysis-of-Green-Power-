import os
import subprocess

BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)
DATA_DIR = os.path.join(
    BASE_DIR,
    "data",
    "raw"
)
def fetch_kaggle_scada():
    print("Fetching Kaggle SCADA Wind Power Data...")
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.getenv("KAGGLE_API_TOKEN"):
        print("Error: KAGGLE_API_TOKEN is not set.")
        print("Set the token in the terminal before running this script.")
        return
    try:
        subprocess.run(
            [
                "kaggle",
                "datasets",
                "download",
                "-d",
                "berkerisen/wind-turbine-scada-dataset",
                "-p",
                DATA_DIR,
                "--unzip"
            ],
            check=True
        )
        print("Kaggle SCADA dataset downloaded successfully.")
        print("Data saved to:", DATA_DIR)
    except FileNotFoundError:
        print("Error: Kaggle CLI is not installed.")
        print("Install it using: pip install kaggle")
    except subprocess.CalledProcessError as error:
        print("Error during Kaggle dataset download:")
        print(error)
if __name__ == "__main__":
    fetch_kaggle_scada()

