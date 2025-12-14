import argparse
import requests
import json
import os

parser = argparse.ArgumentParser(description="Fetch weather data from OpenWeatherMap")
parser.add_argument("--city", required=True, help="City name, e.g. 'Kigali,RW'")
parser.add_argument("--out", required=True, help="Output JSON file path")
args = parser.parse_args()

# Get API key from environment
api_key = os.getenv("WEATHER_API_KEY")
if not api_key:
    raise ValueError("Missing WEATHER_API_KEY in environment")

url = f"https://api.openweathermap.org/data/2.5/weather?q={args.city}&appid={api_key}"

response = requests.get(url)
response.raise_for_status()
data = response.json()

os.makedirs(os.path.dirname(args.out), exist_ok=True)
with open(args.out, "w") as f:
    json.dump(data, f)

print(f"✅ Weather data for {args.city} saved to {args.out}")
