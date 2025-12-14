# dags/init_weather.py
from airflow import DAG
from airflow.utils.dates import days_ago
from airflow.operators.python import PythonOperator
from airflow.providers.common.sql.operators.sql import SQLExecuteQueryOperator
from airflow.models import Connection
from airflow import settings
import os


def create_or_update_connection(conn_id, **kwargs):
    """
    Safely create or update an Airflow connection.
    Filters out invalid parameters (fixes the 'conf' error).
    """

    allowed_fields = {
        "conn_type", "description", "host", "login", "password",
        "schema", "port", "extra"
    }

    # Only include valid Connection() fields
    clean_kwargs = {k: v for k, v in kwargs.items() if k in allowed_fields}

    session = settings.Session()

    existing = session.query(Connection).filter_by(conn_id=conn_id).one_or_none()

    if existing:
        print(f"Updating existing connection: {conn_id}")
        for key, value in clean_kwargs.items():
            setattr(existing, key, value)
        session.commit()
        session.close()
        return f"updated {conn_id}"

    # Create new connection
    print(f"Creating new connection: {conn_id}")
    new_conn = Connection(conn_id=conn_id, **clean_kwargs)
    session.add(new_conn)
    session.commit()
    session.close()
    return f"created {conn_id}"


with DAG(
    dag_id="init_weather",
    description="Initialize weather pipeline: connections and schema",
    schedule_interval=None,   # run manually once
    start_date=days_ago(1),
    catchup=False,
    tags=["init", "weather"],
) as dag:

    # 1. FileSystem connection
    
    create_fs_conn = PythonOperator(
        task_id="create_fs_default_conn",
        python_callable=create_or_update_connection,
        op_kwargs=dict(
            conn_id="fs_default",
            conn_type="fs",
            extra='{"path": "/opt/airflow/data"}',   # ✔ still included
        ),
    )

    # 2. HTTP connection (OpenWeatherMap API)
    
    create_api_conn = PythonOperator(
        task_id="create_weather_api_conn",
        python_callable=create_or_update_connection,
        op_kwargs=dict(
            conn_id="weather_api",
            conn_type="http",
            host="https://api.openweathermap.org",
        ),
    )

    # 3. Postgres connection
    
    create_pg_conn = PythonOperator(
        task_id="create_postgres_conn",
        python_callable=create_or_update_connection,
        op_kwargs=dict(
            conn_id="postgres_conn",
            conn_type="postgres",
            host=os.getenv("POSTGRES_HOST", "postgres"),
            login=os.getenv("POSTGRES_USER", "airflow2"),
            password=os.getenv("POSTGRES_PASSWORD"),
            schema=os.getenv("POSTGRES_DB", "airflow_wheather"),
            port=int(os.getenv("POSTGRES_PORT", "5432")),
        ),
    )

    # 4. Create weather schema (your original table definitions)
    
    create_schema = SQLExecuteQueryOperator(
        task_id="create_weather_tables",
        conn_id="postgres_conn",
        sql="""
        CREATE TABLE IF NOT EXISTS weather_raw (
            city TEXT,
            date DATE,
            data JSONB
        );

        CREATE TABLE IF NOT EXISTS weather_features (
            city TEXT,
            date DATE,
            "temp_C °C" REAL,
            "humidity %" REAL,
            "pressure hPa" REAL,
            "wind_speed m/s" REAL,
            weather_description TEXT
        );

        CREATE TABLE IF NOT EXISTS model_runs (
            run_id TEXT,
            date DATE,
            accuracy REAL,
            model_path TEXT
        );
        """,
    )

    # Task order
    create_fs_conn >> create_api_conn >> create_pg_conn >> create_schema
