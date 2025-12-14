FROM python:3.11-slim

WORKDIR /app

RUN pip install --no-cache-dir pandas sqlalchemy psycopg2-binary

COPY ../../scripts/load.py /app/load.py

ENTRYPOINT []
CMD ["python", "load.py"]
