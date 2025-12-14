FROM python:3.11-slim

WORKDIR /app

RUN pip install --no-cache-dir pandas scikit-learn joblib

COPY ../../scripts/train.py /app/train.py

ENTRYPOINT []
CMD ["python", "train.py"]
