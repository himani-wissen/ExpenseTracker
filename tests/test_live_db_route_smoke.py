from __future__ import annotations

from datetime import date
from uuid import uuid4

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_live_db_route_smoke() -> None:
    unique_email = f"smoke-{uuid4().hex}@example.com"

    register_response = client.post(
        "/auth/register",
        json={
            "full_name": "Smoke Tester",
            "email": unique_email,
            "password": "StrongPass123!",
        },
    )
    assert register_response.status_code == 201, register_response.text

    login_response = client.post(
        "/auth/login",
        data={
            "username": unique_email,
            "password": "StrongPass123!",
        },
    )
    assert login_response.status_code == 200, login_response.text

    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    category_response = client.post(
        "/categories",
        json={
            "name": "Groceries",
            "type": "EXPENSE",
        },
        headers=headers,
    )
    assert category_response.status_code == 201, category_response.text
    category_uuid = category_response.json()["uuid"]

    create_transaction_response = client.post(
        "/transactions",
        json={
            "category_uuid": category_uuid,
            "amount": 25.5,
            "description": "Weekly groceries",
            "transaction_date": date.today().isoformat(),
        },
        headers=headers,
    )
    assert create_transaction_response.status_code == 201, create_transaction_response.text

    transaction_uuid = create_transaction_response.json()["uuid"]
    list_response = client.get("/transactions", headers=headers)
    assert list_response.status_code == 200, list_response.text

    get_response = client.get(f"/transactions/{transaction_uuid}", headers=headers)
    assert get_response.status_code == 200, get_response.text

    delete_response = client.delete(f"/transactions/{transaction_uuid}", headers=headers)
    assert delete_response.status_code == 204, delete_response.text
