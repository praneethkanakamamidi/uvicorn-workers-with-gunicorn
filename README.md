# Gunicorn with Uvicorn Workers

A production-ready demo project for deploying ASGI applications (FastAPI, Starlette) using **Gunicorn** as a process manager with **Uvicorn** workers. Includes Docker, tests, and debug scripts.

---

## Table of Contents

- [Project Summary](#project-summary)
- [What You Get](#what-you-get)
- [Project Structure](#project-structure)
- [API Endpoints](#api-endpoints)
- [Requirements](#requirements)
- [Execution Steps](#execution-steps)
- [Expected Outcomes](#expected-outcomes)
- [Tests and Debug Scripts](#tests-and-debug-scripts)
- [Architecture](#architecture)
- [Configuration Reference](#configuration-reference)
- [Troubleshooting](#troubleshooting)
- [References](#references)

---

## Project Summary

| Item | Details |
|------|---------|
| **Framework** | FastAPI |
| **Server** | Gunicorn + Uvicorn workers (`uvicorn_worker.UvicornWorker`) |
| **Python** | 3.12 (Docker) |
| **Port** | 8000 |
| **Workers** | 4 (configurable via env) |

This repo demonstrates:

- Running a FastAPI app with Gunicorn and Uvicorn workers
- Docker multi-stage build with non-root user
- Docker Compose with healthchecks
- Pytest tests and debug scripts that print results

---

## What You Get

When you run this project:

| Outcome | Description |
|---------|-------------|
| **REST API** | FastAPI app with `/`, `/health`, `/info` endpoints |
| **Interactive docs** | Swagger UI at `/docs`, ReDoc at `/redoc` |
| **4 Uvicorn workers** | Gunicorn master spawns 4 ASGI worker processes |
| **Docker image** | Multi-stage build, ~150MB slim image |
| **Healthcheck** | Docker healthcheck hits `/health` every 30s |
| **Tests** | 8 pytest tests covering all endpoints |
| **Debug scripts** | `run_tests_debug.py` and `debug_live_server.py` |

---

## Project Structure

```
uvicorn-workers-with-gunicorn/
├── app/
│   ├── __init__.py
│   └── main.py              # FastAPI app: /, /health, /info
├── tests/
│   ├── __init__.py
│   ├── conftest.py          # Pytest fixtures (TestClient)
│   └── test_main.py         # 8 tests for root, health, info
├── scripts/
│   ├── run_tests_debug.py   # Runs pytest + smoke test, prints results
│   └── debug_live_server.py # Tests live server, prints endpoint responses
├── requirements.txt         # App + test dependencies
├── Dockerfile               # Multi-stage, Python 3.12-slim, non-root user
├── docker-compose.yml       # Single service, healthcheck, env vars
├── .dockerignore
└── README.md
```

### File Descriptions

| File | Purpose |
|------|---------|
| `app/main.py` | FastAPI application with 3 GET endpoints |
| `tests/conftest.py` | Provides `client` fixture (TestClient) for tests |
| `tests/test_main.py` | Tests for `/`, `/health`, `/info` |
| `scripts/run_tests_debug.py` | Runs smoke test + pytest, prints summary |
| `scripts/debug_live_server.py` | Hits running server endpoints, prints JSON |
| `Dockerfile` | Builder + runtime stages, gunicorn CMD with env vars |
| `docker-compose.yml` | `app` service, port 8000, GUNICORN_* env, healthcheck |

---

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | Welcome message and links |
| GET | `/health` | Health check (for load balancers, Docker) |
| GET | `/info` | Deployment info (workers, hostname from env) |

### Example Requests & Responses

**GET /**  
Response: `200 OK`

```json
{
  "message": "Hello from Gunicorn + Uvicorn",
  "docs": "/docs",
  "health": "/health"
}
```

**GET /health**  
Response: `200 OK`

```json
{
  "status": "ok"
}
```

**GET /info**  
Response: `200 OK` (values from environment)

```json
{
  "workers": "4",
  "hostname": "gunicorn-uvicorn-demo"
}
```

---

## Requirements

### `requirements.txt`

```
fastapi>=0.115.0
gunicorn>=23.0.0
uvicorn[standard]>=0.32.0
uvicorn-worker>=0.3.0

# Test dependencies
pytest>=8.0.0
httpx>=0.27.0
```

| Package | Purpose |
|---------|---------|
| `fastapi` | Web framework |
| `gunicorn` | Process manager |
| `uvicorn[standard]` | ASGI server (with uvloop, httptools) |
| `uvicorn-worker` | Gunicorn worker class for ASGI |
| `pytest` | Test runner |
| `httpx` | Required by FastAPI TestClient |

---

## Execution Steps

### Option A: Run Locally

| Step | Command |
|------|---------|
| 1 | `cd uvicorn-workers-with-gunicorn` |
| 2 | `pip install -r requirements.txt` |
| 3 | `gunicorn app.main:app --workers 4 --worker-class uvicorn_worker.UvicornWorker --bind 0.0.0.0:8000` |
| 4 | Open http://localhost:8000 or `curl http://localhost:8000/` |

Full command with logging:

```bash
gunicorn app.main:app \
  --workers 4 \
  --worker-class uvicorn_worker.UvicornWorker \
  --bind 0.0.0.0:8000 \
  --access-logfile - \
  --error-logfile - \
  --log-level info
```

### Option B: Docker Compose

| Step | Command |
|------|---------|
| 1 | `cd uvicorn-workers-with-gunicorn` |
| 2 | `docker compose up --build` |
| 3 | Open http://localhost:8000 |
| 4 | `docker compose down` (when done) |

### Option C: Docker Only

| Step | Command |
|------|---------|
| 1 | `cd uvicorn-workers-with-gunicorn` |
| 2 | `docker build -t gunicorn-uvicorn-demo .` |
| 3 | `docker run -p 8000:8000 gunicorn-uvicorn-demo` |
| 4 | Open http://localhost:8000 |

---

## Expected Outcomes

### Local / Docker Run

- **Console**: Gunicorn startup logs, "Listening at", "Booting worker" for each of 4 workers
- **http://localhost:8000**: JSON with `message`, `docs`, `health`
- **http://localhost:8000/docs**: Swagger UI with 3 endpoints
- **http://localhost:8000/health**: `{"status":"ok"}`
- **http://localhost:8000/info**: `{"workers":"4","hostname":"..."}` (hostname varies)

### Docker Compose

- Container `gunicorn-uvicorn-demo` starts
- Healthcheck runs every 30s; container reports `healthy` after ~10s
- Same API responses as above

### Tests

```bash
pytest tests/ -v
```

Expected: **8 passed** (3 for `/`, 2 for `/health`, 3 for `/info`)

### Debug Scripts

**`python scripts/run_tests_debug.py`**

- API smoke test: GET `/`, `/health`, `/info` via TestClient, prints response JSON
- Pytest run: full test output
- Summary: `Smoke test: PASS`, `Pytest: PASS`

**`python scripts/debug_live_server.py`** (server must be running)

- GETs each endpoint and prints response
- Summary: `All endpoints OK ✓` or failure details

---

## Tests and Debug Scripts

### Run Tests

```bash
pip install -r requirements.txt
pytest tests/ -v
```

### Debug Script: Tests + Smoke Check

Runs pytest and smoke test, prints results:

```bash
python scripts/run_tests_debug.py
```

### Debug Script: Live Server

Tests a running server (Gunicorn, Docker). Start the server first:

```bash
python scripts/debug_live_server.py
```

Custom base URL:

```bash
BASE_URL=http://localhost:9000 python scripts/debug_live_server.py
```

---

## Architecture

```
                    ┌─────────────────────────────────────────┐
                    │              Gunicorn Master             │
                    │  (Binds 0.0.0.0:8000, manages workers)  │
                    └─────────────────┬───────────────────────┘
                                      │
          ┌───────────────────────────┼───────────────────────────┐
          │                           │                           │
          ▼                           ▼                           ▼
┌─────────────────┐         ┌─────────────────┐         ┌─────────────────┐
│ Uvicorn Worker 1│         │ Uvicorn Worker 2│   ...   │ Uvicorn Worker 4│
│  app.main:app   │         │  app.main:app   │         │  app.main:app   │
└─────────────────┘         └─────────────────┘         └─────────────────┘
```

- **Gunicorn master**: Listens on port 8000, distributes requests to workers.
- **Uvicorn workers**: Each runs the FastAPI app (`app.main:app`).

---

## Configuration Reference

### Docker Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `GUNICORN_WORKERS` | 4 | Number of worker processes |
| `GUNICORN_BIND` | 0.0.0.0:8000 | Bind address:port |
| `GUNICORN_TIMEOUT` | 120 | Worker timeout (seconds) |
| `GUNICORN_KEEPALIVE` | 5 | Keep-alive timeout |
| `HOSTNAME` | gunicorn-uvicorn-demo | Shown in `/info` |

### Gunicorn Options (Dockerfile CMD)

- `--workers`, `--worker-class uvicorn_worker.UvicornWorker`
- `--bind`, `--timeout`, `--keepalive`
- `--access-logfile -`, `--error-logfile -`, `--log-level info`

---

## Troubleshooting

### `ModuleNotFoundError: No module named 'uvicorn_worker'`

```bash
pip install uvicorn-worker
```

### Workers timing out (502)

Increase timeout: `--timeout 120` or set `GUNICORN_TIMEOUT=120`.

### Address already in use

Stop the process on port 8000 or use a different port, e.g. `--bind 0.0.0.0:9000`.

### Docker build fails

Ensure Dockerfile is in project root and `app/`, `requirements.txt` exist.

---

## References

- [FastAPI Deployment - Server Workers](https://fastapi.tiangolo.com/deployment/server-workers/)
- [Gunicorn Documentation](https://docs.gunicorn.org/)
- [Uvicorn Documentation](https://www.uvicorn.org/)
- [uvicorn-worker](https://github.com/Kludex/uvicorn-worker)
