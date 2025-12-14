FROM python:3.11-slim

WORKDIR /app

# Install dependencies
RUN pip install --no-cache-dir requests

# Copy script
COPY ../../scripts/fetch.py /app/fetch.py

# Allow Airflow to supply arguments freely
ENTRYPOINT []
CMD ["python", "fetch.py"]

