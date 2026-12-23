
from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health_check():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_login_with_invalid_credentials():
    response = client.post(
        "/api/auth/login",
        json={
            "email": "wronguser@example.com",
            "password": "WrongPassword123"
        }
    )

    assert response.status_code == 401


def test_current_user_without_token():
    response = client.get("/api/auth/me")

    assert response.status_code == 401
