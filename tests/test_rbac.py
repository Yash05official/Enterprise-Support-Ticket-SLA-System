
from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_admin_users_endpoint_requires_login():
    response = client.get("/api/users/")

    assert response.status_code == 401


def test_admin_create_user_requires_login():
    response = client.post(
        "/api/users/",
        json={
            "name": "Test Employee",
            "email": "testemployee@example.com",
            "password": "Test@12345",
            "role": "Employee"
        }
    )

    assert response.status_code == 401
