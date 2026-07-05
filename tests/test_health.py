from fastapi.testclient import TestClient

from nexus.main import app


def test_health_endpoint_returns_expected_payload() -> None:
    client = TestClient(app)

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "platform": "Nexus",
        "version": "0.1.0",
    }
