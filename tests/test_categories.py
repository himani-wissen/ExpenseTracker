import pytest


@pytest.fixture()
def headers(auth_headers):
    return auth_headers("cat_user@example.com")


def test_create_category(headers, client):
    resp = client.post(
        "/categories",
        headers=headers,
        json={"name": "groceries", "type": "EXPENSE"},
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["name"] == "Groceries"  # title-cased
    assert body["type"] == "EXPENSE"


def test_create_duplicate_category_conflict(headers, client):
    payload = {"name": "salary", "type": "INCOME"}
    assert client.post("/categories", headers=headers, json=payload).status_code == 201
    resp = client.post("/categories", headers=headers, json=payload)
    assert resp.status_code == 409


def test_list_categories(headers, client):
    client.post(
        "/categories", headers=headers, json={"name": "rent", "type": "EXPENSE"}
    )
    resp = client.get("/categories", headers=headers)
    assert resp.status_code == 200
    names = [c["name"] for c in resp.json()]
    assert "Rent" in names


def test_get_category_not_found(headers, client):
    import uuid

    resp = client.get(f"/categories/{uuid.uuid4()}", headers=headers)
    assert resp.status_code == 404


def test_update_category(headers, client):
    created = client.post(
        "/categories", headers=headers, json={"name": "food", "type": "EXPENSE"}
    ).json()
    resp = client.put(
        f"/categories/{created['uuid']}",
        headers=headers,
        json={"name": "dining", "type": "EXPENSE"},
    )
    assert resp.status_code == 200
    assert resp.json()["name"] == "Dining"


def test_delete_category(headers, client):
    created = client.post(
        "/categories", headers=headers, json={"name": "to_delete", "type": "EXPENSE"}
    ).json()
    resp = client.delete(f"/categories/{created['uuid']}", headers=headers)
    assert resp.status_code == 204


def test_delete_category_with_transactions_conflict(headers, client):
    """Deleting a category that has transactions returns 409, not 500."""
    cat = client.post(
        "/categories", headers=headers, json={"name": "fuel", "type": "EXPENSE"}
    ).json()
    client.post(
        "/transactions",
        headers=headers,
        json={
            "category_uuid": cat["uuid"],
            "amount": "50.00",
            "transaction_date": "2026-01-01",
            "description": "fill up",
        },
    )
    resp = client.delete(f"/categories/{cat['uuid']}", headers=headers)
    assert resp.status_code == 409


def test_user_cannot_access_other_users_category(client, auth_headers):
    h1 = auth_headers("user_a@example.com")
    h2 = auth_headers("user_b@example.com")
    cat = client.post(
        "/categories", headers=h1, json={"name": "private", "type": "EXPENSE"}
    ).json()
    resp = client.get(f"/categories/{cat['uuid']}", headers=h2)
    assert resp.status_code == 404
