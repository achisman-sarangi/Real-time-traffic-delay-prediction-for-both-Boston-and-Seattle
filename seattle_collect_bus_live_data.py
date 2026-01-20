import requests
import json
import time
import pandas as pd
from datetime import datetime
import os
import sys

# URL for King County Metro TripUpdates
TRIP_UPDATES_URL = "https://s3.amazonaws.com/kcm-alerts-realtime-prod/tripupdates_enhanced.json"
OUTPUT_FILE = "seattle_trip_updates_history.csv"
CHECK_INTERVAL = 300  # Fetch every 300 seconds (5 minutes)

def fetch_trip_updates():
    try:
        response = requests.get(TRIP_UPDATES_URL)
        response.raise_for_status()
        data = response.json()
        return data
    except Exception as e:
        print(f"Error fetching data: {e}")
        return None

def parse_updates(data, fetch_timestamp):
    records = []
    if not data or 'entity' not in data:
        return records

    for entity in data['entity']:
        # UPDATED: Check for 'trip_update' (snake_case)
        if 'trip_update' in entity:
            trip_update = entity['trip_update']
            
            # UPDATED: specific keys based on your debug output
            trip = trip_update.get('trip', {})
            trip_id = trip.get('trip_id')
            route_id = trip.get('route_id')
            vehicle_id = trip_update.get('vehicle', {}).get('id')
            
            # UPDATED: Check for 'stop_time_update' (snake_case)
            if 'stop_time_update' in trip_update:
                for stop_update in trip_update['stop_time_update']:
                    stop_id = stop_update.get('stop_id')
                    stop_sequence = stop_update.get('stop_sequence')
                    
                    # Extract arrival delay
                    arrival_delay = None
                    if 'arrival' in stop_update and 'delay' in stop_update['arrival']:
                        arrival_delay = stop_update['arrival']['delay']
                        
                    # Extract departure delay
                    departure_delay = None
                    if 'departure' in stop_update and 'delay' in stop_update['departure']:
                        departure_delay = stop_update['departure']['delay']
                        
                    # Only keep records that have some delay info
                    if arrival_delay is not None or departure_delay is not None:
                        records.append({
                            'fetch_timestamp': fetch_timestamp,
                            'trip_id': trip_id,
                            'route_id': route_id,
                            'vehicle_id': vehicle_id,
                            'stop_id': stop_id,
                            'stop_sequence': stop_sequence,
                            'arrival_delay': arrival_delay,
                            'departure_delay': departure_delay
                        })
    return records

def main():
    print(f"Starting data collection. Saving to {OUTPUT_FILE}")
    print(f"Press Ctrl+C to stop.")
    
    # Check if file exists to write header
    file_exists = os.path.isfile(OUTPUT_FILE)
    
    while True:
        now = datetime.now()
        print(f"[{now}] Fetching updates...")
        
        data = fetch_trip_updates()
        if data:
            # Use current time as fetch timestamp since header timestamp might be missing or old
            fetch_timestamp = int(time.time())
            records = parse_updates(data, fetch_timestamp)
            
            if records:
                df = pd.DataFrame(records)
                # Append to CSV
                df.to_csv(OUTPUT_FILE, mode='a', header=not file_exists, index=False)
                file_exists = True # Header is now written
                print(f"   Saved {len(records)} records.")
            else:
                print("   No relevant records found (parsed 0 items).")
        
        print(f"   Waiting {CHECK_INTERVAL} seconds...")
        time.sleep(CHECK_INTERVAL)

if __name__ == "__main__":
    main()