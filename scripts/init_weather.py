# scripts/init_weather.py

from sqlalchemy import create_engine, MetaData, Table, Column, Integer, String, Float, Date
import sys

def create_weather_schema(conn_str):
    engine = create_engine(conn_str)
    metadata = MetaData()

    weather_features = Table(
        "weather_features",
        metadata,
        Column("id", Integer, primary_key=True, autoincrement=True),
        Column("city", String(50), nullable=False),
        Column("date", Date, nullable=False),
        Column("temp_C °C", Float),
        Column("humidity %", Integer),
        Column("pressure hPa", Integer),
        Column("wind_speed m/s", Float),
        Column("weather_description", String(100))
    )

    metadata.create_all(engine)
    print("✅ weather_features table created (if not exists).")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python scripts/init_weather.py <connection_string>")
    conn_str = sys.argv[1]
    create_weather_schema(conn_str)
