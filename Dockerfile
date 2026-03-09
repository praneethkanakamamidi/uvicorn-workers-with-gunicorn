# Build stage - optional, for smaller final image
FROM python:3.12-slim as builder

WORKDIR /build

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

# Runtime stage
FROM python:3.12-slim

WORKDIR /app

# Copy installed packages from builder
COPY --from=builder /root/.local /root/.local
ENV PATH=/root/.local/bin:$PATH

# Copy application code
COPY app/ ./app/
COPY requirements.txt .

# Create non-root user for security
RUN useradd --create-home --shell /bin/bash appuser && chown -R appuser:appuser /app
USER appuser

# Gunicorn configuration
ENV GUNICORN_WORKERS=4
ENV GUNICORN_BIND=0.0.0.0:8000
ENV GUNICORN_TIMEOUT=120
ENV GUNICORN_KEEPALIVE=5

EXPOSE 8000

# Run Gunicorn with Uvicorn workers
CMD gunicorn app.main:app \
    --workers ${GUNICORN_WORKERS} \
    --worker-class uvicorn_worker.UvicornWorker \
    --bind ${GUNICORN_BIND} \
    --timeout ${GUNICORN_TIMEOUT} \
    --keepalive ${GUNICORN_KEEPALIVE} \
    --access-logfile - \
    --error-logfile - \
    --log-level info
