import argparse
import json
import os
import pandas as pd
from datetime import datetime

# --- Parse arguments ---
parser = argparse.ArgumentParser(description="Transform raw weather JSON to structured CSV")
parser.add_argument("input_json", help="Path to raw JSON file")
parser.add_argument("output_dir", help="Directory to save processed CSV")
args = parser.parse_args()

# --- Load raw JSON ---
with open(args.input_json, "r") as f:
    data = json.load(f)

# --- Extract features ---
city = data.get("name", "Unknown")
timestamp = data.get("dt", None)
date = datetime.utcfromtimestamp(timestamp).date() if timestamp else "Unknown"

main = data.get("main", {})
wind = data.get("wind", {})
weather_list = data.get("weather", [])

record = {
    "city": city,
    "date": date,
    "temp_C °C": main.get("temp"),                 # Kelvin, will convert below
    "humidity %": main.get("humidity"),           # %
    "pressure hPa": main.get("pressure"),           # hPa
    "wind_speed m/s": wind.get("speed"),            # m/s
    "weather_description": weather_list[0].get("description") if weather_list else None,
}

# --- Normalize temperature to Celsius ---
if record["temp_C °C"] is not None:
    record["temp_C °C"] = round(record["temp_C °C"] - 273.15, 2)

# --- Save to CSV ---
df = pd.DataFrame([record])
os.makedirs(args.output_dir, exist_ok=True)

city_safe = city.replace(" ", "_")
csv_path = os.path.join(args.output_dir, f"{city_safe}_{date}.csv")
df.to_csv(csv_path, index=False)

print(f"✅ Transformed weather data saved to {csv_path}")
