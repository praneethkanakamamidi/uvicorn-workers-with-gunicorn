"""
Tests for the FastAPI demo application.
"""
import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client() -> TestClient:
    """Create a test client."""
    return TestClient(app)


class TestRootEndpoint:
    """Tests for GET /."""

    def test_returns_200(self, client: TestClient):
        """Root endpoint returns 200 OK."""
        response = client.get("/")
        assert response.status_code == 200

    def test_returns_expected_message(self, client: TestClient):
        """Root endpoint returns correct message and links."""
        response = client.get("/")
        data = response.json()
        assert data["message"] == "Hello from Gunicorn + Uvicorn"
        assert "/docs" in data["docs"]
        assert "/health" in data["health"]


class TestHealthEndpoint:
    """Tests for GET /health."""

    def test_returns_200(self, client: TestClient):
        """Health endpoint returns 200 OK."""
        response = client.get("/health")
        assert response.status_code == 200

    def test_returns_ok_status(self, client: TestClient):
        """Health endpoint returns status ok."""
        response = client.get("/health")
        assert response.json() == {"status": "ok"}


class TestInfoEndpoint:
    """Tests for GET /info."""

    def test_returns_200(self, client: TestClient):
        """Info endpoint returns 200 OK."""
        response = client.get("/info")
        assert response.status_code == 200

    def test_returns_workers_and_hostname(self, client: TestClient):
        """Info endpoint returns workers and hostname keys."""
        response = client.get("/info")
        data = response.json()
        assert "workers" in data
        assert "hostname" in data

    def test_workers_and_hostname_are_strings(self, client: TestClient):
        """Info returns string values for workers and hostname."""
        response = client.get("/info")
        data = response.json()
        assert isinstance(data["workers"], str)
        assert isinstance(data["hostname"], str)
