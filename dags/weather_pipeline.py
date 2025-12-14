import os
from airflow import DAG
from airflow.providers.docker.operators.docker import DockerOperator
from airflow.sensors.filesystem import FileSensor
from airflow.utils.dates import days_ago
from docker.types import Mount


# Pull weather data
CITIES = ["Kigali,RW", "Nairobi,KE", "Kampala,UG"]

# Base path (inside Airflow and inside containers)
DATA_ROOT = "/opt/airflow/data/weather"

DATABASE_URL = os.getenv("DATABASE_URL")


with DAG(
    dag_id="weather_pipeline",
    description="Daily weather pipeline: fetch → transform → train → load",
    schedule_interval="@daily",
    start_date=days_ago(1),
    catchup=False,
    tags=["weather", "etl", "ml"],
) as dag:

    fetch_tasks = []
    transform_tasks = []

    for city in CITIES:
        city_safe = city.replace(",", "_")

        # Airflow-templated paths
        raw_rel_path = f"weather/raw/{city_safe}/{{{{ ds }}}}.json"
        raw_abs_path = f"{DATA_ROOT}/raw/{city_safe}/{{{{ ds }}}}.json"
        processed_dir = f"{DATA_ROOT}/processed/{city_safe}"

        # Fetch stage
        fetch = DockerOperator(
            task_id=f"fetch_{city_safe}",
            image="minani/fetch_weather:v1.0.0",
            command=f"python fetch.py --city '{city}' --out {raw_abs_path}",
            docker_url="unix://var/run/docker.sock",
            network_mode="airflow_weather_default",
            mounts=[
                Mount(
                    source="/home/ubuntu/airflow_weather/data",
                    target="/opt/airflow/data",
                    type="bind",
                )
            ],
            environment={
                "WEATHER_API_KEY": os.getenv("WEATHER_API_KEY")
            },
            do_xcom_push=False,
        )
        fetch_tasks.append(fetch)

        # File Sensor – waits for raw JSON
        wait_raw = FileSensor(
            task_id=f"wait_raw_{city_safe}",
            filepath=raw_rel_path,
            fs_conn_id="fs_default",
            poke_interval=30,
            timeout=10 * 60,
        )

        # Transform stage
        transform = DockerOperator(
            task_id=f"transform_{city_safe}",
            image="minani/transform_weather:v1.0.0",
            command=f"python transform.py {raw_abs_path} {processed_dir}",
            docker_url="unix://var/run/docker.sock",
            network_mode="airflow_weather_default",
            mounts=[
                Mount(
                    source="/home/ubuntu/airflow_weather/data",
                    target="/opt/airflow/data",
                    type="bind",
                )
            ],
            do_xcom_push=False,
        )
        transform_tasks.append(transform)

        # Chain tasks: fetch → wait → transform
        fetch >> wait_raw >> transform

    # Train stage
    train = DockerOperator(
        task_id="merge_and_train",
        image="minani/train_weather:v1.0.0",
        command=(
            "python train.py "
            f"{DATA_ROOT}/processed "
            "'{{ ds }}' "
            f"--db {DATABASE_URL} "
            f"--out {DATA_ROOT}/models"
        ),
        docker_url="unix://var/run/docker.sock",
        network_mode="airflow_weather_default",
        mounts=[
            Mount(
                source="/home/ubuntu/airflow_weather/data",
                target="/opt/airflow/data",
                type="bind",
            )
        ],
        do_xcom_push=False,
    )

    # Load stage 
    load = DockerOperator(
        task_id="load_features",
        image="minani/load_weather:v1.0.0",
        command=f"python load.py {DATA_ROOT}/processed {DATABASE_URL}",
        docker_url="unix://var/run/docker.sock",
        network_mode="airflow_weather_default",
        mounts=[
            Mount(
                source="/home/ubuntu/airflow_weather/data",
                target="/opt/airflow/data",
                type="bind",
            )
        ],
        do_xcom_push=False,
    )

   
    transform_tasks >> train >> load
