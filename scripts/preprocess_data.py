import os
import pandas as pd

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'raw')
PROCESSED_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'processed')

def process_uci_data():
    file_path = os.path.join(DATA_DIR, 'household_power_consumption.txt')
    if not os.path.exists(file_path):
        print("UCI dataset not found. Skipping.")
        return
        
    print("Processing UCI dataset...")
    # Read first 1000 rows as a test
    df = pd.read_csv(file_path, sep=';', na_values=['?'], nrows=1000)
    
    # Combine date and time
    df['timestamp'] = pd.to_datetime(df['Date'] + ' ' + df['Time'], format='%d/%m/%Y %H:%M:%S')
    df = df.drop(['Date', 'Time'], axis=1)
    
    output_path = os.path.join(PROCESSED_DIR, 'uci_processed_sample.csv')
    df.to_csv(output_path, index=False)
    print(f"Sample processed and saved to {output_path}")

def main():
    os.makedirs(PROCESSED_DIR, exist_ok=True)
    process_uci_data()
    print("Data preprocessing complete.")

if __name__ == "__main__":
    main()
