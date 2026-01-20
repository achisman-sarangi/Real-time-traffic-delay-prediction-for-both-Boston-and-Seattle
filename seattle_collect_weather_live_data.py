import requests
import pandas as pd
from datetime import datetime
import time
import os

# Seattle coordinates
LAT = 47.6062
LON = -122.3321
OUTPUT_FILE = "seattle_weather_history.csv"
CHECK_INTERVAL = 900  # Fetch every 15 minutes

def fetch_weather():
    try:
        # Fetching current weather from Open-Meteo
        url = f"https://api.open-meteo.com/v1/forecast?latitude={LAT}&longitude={LON}&current=temperature_2m,relative_humidity_2m,rain,showers,snowfall,wind_speed_10m&wind_speed_unit=ms&timezone=auto"
        response = requests.get(url)
        data = response.json()
        
        current = data.get('current', {})
        return current
    except Exception as e:
        print(f"Error fetching weather: {e}")
        return None

def main():
    print(f"Starting weather collection for Seattle. Saving to {OUTPUT_FILE}")
    
    file_exists = os.path.isfile(OUTPUT_FILE)
    
    while True:
        now = datetime.now()
        timestamp = int(time.time())
        weather_data = fetch_weather()
        
        if weather_data:
            # Flatten the data for CSV
            record = {
                'timestamp': timestamp,
                'datetime': now.isoformat(),
                'temperature_c': weather_data.get('temperature_2m'),
                'humidity': weather_data.get('relative_humidity_2m'),
                'rain_mm': weather_data.get('rain'),
                'showers_mm': weather_data.get('showers'),
                'snowfall_cm': weather_data.get('snowfall'),
                'wind_speed_ms': weather_data.get('wind_speed_10m')
            }
            
            df = pd.DataFrame([record])
            df.to_csv(OUTPUT_FILE, mode='a', header=not file_exists, index=False)
            file_exists = True
            print(f"[{now}] Saved weather record: {record['temperature_c']}°C, Rain: {record['rain_mm']}mm")
        
        time.sleep(CHECK_INTERVAL)

if __name__ == "__main__":
    main()
