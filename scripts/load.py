import argparse
import os
import glob
import pandas as pd
from sqlalchemy import create_engine

parser = argparse.ArgumentParser(description="Load processed weather data into Postgres")
parser.add_argument("processed_root", help="Root directory containing processed CSVs")
parser.add_argument("db_url", help="Database connection string")
args = parser.parse_args()

engine = create_engine(args.db_url)

# Load all CSVs
pattern = os.path.join(args.processed_root, "*", "*.csv")
files = glob.glob(pattern)

for f in files:
    df = pd.read_csv(f)
    df.to_sql("weather_features", engine, if_exists="append", index=False)
    print(f"✅ Loaded {f} into weather_features table")
