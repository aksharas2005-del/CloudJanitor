
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


def test_home():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["application"] == "CloudJanitor"
    assert response.json()["version"] == "0.1.0"


def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    assert response.json()["service"] == "cloudjanitor-backend"


def test_docs():
    response = client.get("/docs")

    assert response.status_code == 200


def test_invalid_endpoint():
    response = client.get("/invalid")

    assert response.status_code == 404
