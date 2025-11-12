# Works on all hosts (and Raspberry Pi): multi-arch official image
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Your app will listen on this port inside the container
ENV PORT=8080
EXPOSE 8080

# Serve Flask via Gunicorn in production
CMD gunicorn app:app --bind 0.0.0.0:${PORT} --workers 2 --threads 4 --timeout 120