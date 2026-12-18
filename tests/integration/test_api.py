from app.main import create_app
from fastapi.testclient import TestClient


def test_health_endpoint() -> None:
    application = create_app()

    with TestClient(application) as client:
        response = client.get("/api/v1/test/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_openapi_endpoint() -> None:
    application = create_app()

    with TestClient(application) as client:
        response = client.get("/openapi.json")

    assert response.status_code == 200

    schema = response.json()

    assert schema["info"]["title"] == "LMS API test environment"
    assert "/api/v1/test/health" in schema["paths"]
