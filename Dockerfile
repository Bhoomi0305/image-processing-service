FROM python:3.11-slim

WORKDIR /app

# Install system dependencies required for OpenCV and PostgreSQL bindings
RUN apt-get update && apt-get install -y \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libpq-dev \
    gcc \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application source code
COPY . .

# Ensure the app folder is detectable by Python module path
ENV PYTHONPATH=/app
