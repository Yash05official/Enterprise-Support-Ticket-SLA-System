
from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_get_tickets_without_login():
    response = client.get("/api/tickets/")

    assert response.status_code == 401


def test_create_ticket_without_login():
    response = client.post(
        "/api/tickets/",
        json={
            "title": "Laptop not working",
            "description": "Laptop is not starting.",
            "category": "Hardware",
            "priority": "High"
        }
    )

    assert response.status_code == 401
