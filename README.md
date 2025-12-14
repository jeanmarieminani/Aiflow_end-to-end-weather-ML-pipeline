![WeatherFlow-ML Architecture](docs/weather_pipeline_architecture.png)
🌦️  WeatherFlow-ML
=================

An end-to-end, production-grade Weather Data & Machine Learning pipeline
orchestrated with Apache Airflow and Docker.

This project demonstrates a real-world Data Engineering + MLOps workflow,
from external API ingestion to ML training and data loading into PostgreSQL.


Data Source
-----------
Weather data is fetched daily from the OpenWeatherMap API:
https://openweathermap.org/api


Pipeline Overview
-----------------
The pipeline is fully automated and scheduled using Apache Airflow.

1. Data Ingestion (Fetch)
   - Every day, weather data is pulled from OpenWeatherMap.
   - Data is fetched in parallel for three cities:
     • Kigali, Rwanda
     • Nairobi, Kenya
     • Kampala, Uganda
   - Raw weather data is stored as JSON files.

2. File Monitoring
   - Airflow FileSensor checks for the presence of daily weather JSON files
     before downstream processing begins.

3. Data Transformation
   - Raw JSON weather data is transformed into structured, analytics-ready
     datasets (CSV / features).
   - Extracted features include:
     • temperature (°C)
     • humidity
     • pressure
     • wind speed
     • general weather condition (cloudy, rainy, clear, etc.)

4. Machine Learning Training
   - Transformed data from all cities is merged.
   - A daily ML training job is executed to build or update a weather model.
   - Trained models are stored for reuse.

5. Data Loading
   - Final features are loaded into a PostgreSQL database.
   - Enables downstream analytics and visualization per city and per day.


Docker Images
-------------
All pipeline steps are containerized and published on Docker Hub.

Pull the images using:

Fetch Weather Image:
docker pull minani/fetch_weather:v1.0.0

Transform Weather Image:
docker pull minani/transform_weather:v1.0.0

Train Weather ML Image:
docker pull minani/train_weather:v1.0.0

Load Weather Data Image:
docker pull minani/load_weather:v1.0.0


Technologies Used
-----------------
- Apache Airflow (DAG orchestration)
- Docker & Docker Compose
- OpenWeatherMap API
- Python
- PostgreSQL
- Pandas
- Scikit-learn
- Celery & Redis (Airflow executor)


Key Features
------------
- Fully automated daily pipeline
- Parallel processing per city
- Clear separation of concerns (fetch, transform, train, load)
- Production-ready containerization
- Designed for scalability and observability
- Real-world MLOps architecture


Use Cases
---------
- Daily weather analytics per city
- Historical weather trend analysis
- ML-driven weather insights
- Dashboarding and visualization from PostgreSQL


Project Structure
-----------------
- dags/        → Airflow DAG definitions
- docker/      → Dockerfiles per pipeline step
- scripts/     → Python logic for each task
- data/        → Raw, processed, and model artifacts
- logs/        → Airflow logs


Author
------
Jean-Marie V.  Minani
Email: jeanmarie.minani2@gmail.com
