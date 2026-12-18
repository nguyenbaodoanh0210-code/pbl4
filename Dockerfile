# Production/Cloud HTTPS container for PBL4 Smart Outdoor Garden (API + Web + MQTT worker)
# Supports Render, Railway, Fly.io, and Hugging Face Spaces (UID 1000, dynamic $PORT).
FROM python:3.12-slim

ARG INSTALL_VISION=false

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    KERAS_HOME=/tmp/keras \
    TF_CPP_MIN_LOG_LEVEL=2 \
    PORT=8000

WORKDIR /app

# Create non-root user with UID 1000 (required by Hugging Face Spaces and cloud best practice)
RUN useradd --create-home --uid 1000 --shell /bin/sh appuser

COPY api/requirements-cloud.txt api/requirements-vision.txt /app/api/
RUN pip install --upgrade pip \
    && pip install -r /app/api/requirements-cloud.txt \
    && if [ "$INSTALL_VISION" = "true" ]; then pip install -r /app/api/requirements-vision.txt; fi

# Copy backend code, vision model metadata/weights, and static frontend dashboard
COPY api/main.py /app/api/main.py
COPY api/app /app/api/app
COPY api/ml_models/plant_disease_model.tflite /app/api/ml_models/plant_disease_model.tflite
COPY api/ml_models/plant_disease_model_metadata.json /app/api/ml_models/plant_disease_model_metadata.json
COPY api/ml_models/plant_disease_class_names.json /app/api/ml_models/plant_disease_class_names.json
COPY frontend /app/frontend

# Prepare writable runtime directories for hardware lock and camera uploads
RUN mkdir -p /app/api/.runtime /app/api/uploads/camera \
    && chown -R 1000:1000 /app/api/.runtime /app/api/uploads

USER appuser
WORKDIR /app/api

EXPOSE 8000 7860

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD python -c "import os, urllib.request; urllib.request.urlopen(f'http://127.0.0.1:{os.getenv(\"PORT\", \"8000\")}/health', timeout=4)"

# Strictly 1 worker so HardwareRuntime runs a single MQTT subscriber & irrigation watchdog.
CMD ["sh", "-c", "exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000} --workers 1 --proxy-headers --forwarded-allow-ips='*'"]
