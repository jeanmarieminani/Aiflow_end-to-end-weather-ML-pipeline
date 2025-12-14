import argparse
import os
import glob
import pandas as pd
from sklearn.linear_model import LinearRegression
import joblib

parser = argparse.ArgumentParser(description="Train ML model on weather data")
parser.add_argument("processed_root", help="Root directory containing processed CSVs")
parser.add_argument("date", help="Date string (YYYY-MM-DD)")
parser.add_argument("--db", help="Database URL (optional, for logging)", default=None)
parser.add_argument("--out", help="Output directory for model", required=True)
args = parser.parse_args()

# Collect CSVs for the given date
pattern = os.path.join(args.processed_root, "*", f"*_{args.date}.csv")
files = glob.glob(pattern)

dfs = [pd.read_csv(f) for f in files]
df = pd.concat(dfs, ignore_index=True)

print("=== Training Data ===")
print(df)

# Simple regression: predict temp_C from humidity + wind_speed
X = df[["humidity %", "wind_speed m/s"]]
y = df["temp_C °C"]

model = LinearRegression()
model.fit(X, y)

os.makedirs(args.out, exist_ok=True)
model_path = os.path.join(args.out, f"weather_model_{args.date}.pkl")
joblib.dump(model, model_path)

print(f"✅ Model trained and saved to {model_path}")
