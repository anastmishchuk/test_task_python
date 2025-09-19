FROM python:3.9-slim

WORKDIR /app

RUN pip install celery redis requests

COPY main.py .
COPY celery_app.py .

RUN mkdir -p /app/data

CMD ["python", "main.py"]
