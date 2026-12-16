from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["app"] == "PREIS AI"


def test_config_endpoint_lists_domains():
    response = client.get("/api/config")
    assert response.status_code == 200
    assert "research" in response.json()["domains"]
    assert "engineering" in response.json()["domains"]
