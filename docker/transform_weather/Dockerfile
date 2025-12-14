FROM python:3.11-slim

WORKDIR /app

RUN pip install --no-cache-dir pandas

COPY ../../scripts/transform.py /app/transform.py

ENTRYPOINT []
CMD ["python", "transform.py"]
