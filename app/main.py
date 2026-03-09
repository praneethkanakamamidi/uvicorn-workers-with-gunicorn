"""
FastAPI demo application for Gunicorn + Uvicorn workers deployment.
"""
from fastapi import FastAPI

app = FastAPI(
    title="Gunicorn + Uvicorn Demo API",
    description="Demo API running with Gunicorn process manager and Uvicorn ASGI workers",
    version="1.0.0",
)


@app.get("/")
def read_root():
    """Root endpoint - simple welcome message."""
    return {
        "message": "Hello from Gunicorn + Uvicorn",
        "docs": "/docs",
        "health": "/health",
    }


@app.get("/health")
def health():
    """Health check endpoint for load balancers and container orchestration."""
    return {"status": "ok"}


@app.get("/info")
def info():
    """Returns basic info about the deployment."""
    import os
    return {
        "workers": os.environ.get("GUNICORN_WORKERS", "N/A"),
        "hostname": os.environ.get("HOSTNAME", "localhost"),
    }
