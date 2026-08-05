import uuid

import pytest


@pytest.fixture()
def setup(client, auth_headers):
    headers = auth_headers("tx_user@example.com")
    cat = client.post(
        "/categories", headers=headers, json={"name": "salary", "type": "INCOME"}
    ).json()
    return headers, cat


def test_create_transaction(client, setup):
    headers, cat = setup
    resp = client.post(
        "/transactions",
        headers=headers,
        json={
            "category_uuid": cat["uuid"],
            "amount": "2500.00",
            "transaction_date": "2026-01-15",
            "description": "Jan salary",
        },
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["amount"] == "2500.00"
    assert body["category_name"] == "Salary"
    assert body["category_type"] == "INCOME"


def test_create_transaction_invalid_category(client, setup):
    headers, _ = setup
    resp = client.post(
        "/transactions",
        headers=headers,
        json={
            "category_uuid": str(uuid.uuid4()),
            "amount": "10.00",
            "transaction_date": "2026-01-01",
        },
    )
    assert resp.status_code == 400


def test_create_transaction_negative_amount_rejected(client, setup):
    headers, cat = setup
    resp = client.post(
        "/transactions",
        headers=headers,
        json={
            "category_uuid": cat["uuid"],
            "amount": "-10.00",
            "transaction_date": "2026-01-01",
        },
    )
    assert resp.status_code == 422


def test_list_transactions_paginated(client, setup):
    headers, cat = setup
    for i in range(3):
        client.post(
            "/transactions",
            headers=headers,
            json={
                "category_uuid": cat["uuid"],
                "amount": f"{100 + i}.00",
                "transaction_date": f"2026-01-{i + 1:02d}",
            },
        )
    resp = client.get("/transactions?limit=2&offset=0", headers=headers)
    assert resp.status_code == 200
    body = resp.json()
    assert isinstance(body, dict)
    assert body["total"] == 3
    assert len(body["items"]) == 2
    assert body["limit"] == 2
    assert body["offset"] == 0


def test_list_transactions_filter_by_category(client, setup):
    headers, cat = setup
    other = client.post(
        "/categories", headers=headers, json={"name": "bonus", "type": "INCOME"}
    ).json()
    client.post(
        "/transactions",
        headers=headers,
        json={
            "category_uuid": cat["uuid"],
            "amount": "100.00",
            "transaction_date": "2026-01-01",
        },
    )
    client.post(
        "/transactions",
        headers=headers,
        json={
            "category_uuid": other["uuid"],
            "amount": "200.00",
            "transaction_date": "2026-01-02",
        },
    )
    resp = client.get(
        f"/transactions?category_uuid={other['uuid']}", headers=headers
    )
    body = resp.json()
    assert body["total"] == 1


def test_update_transaction_partial(client, setup):
    headers, cat = setup
    tx = client.post(
        "/transactions",
        headers=headers,
        json={
            "category_uuid": cat["uuid"],
            "amount": "100.00",
            "transaction_date": "2026-01-01",
            "description": "old",
        },
    ).json()
    # Only update description (partial PATCH-like via PUT with optional fields)
    resp = client.put(
        f"/transactions/{tx['uuid']}",
        headers=headers,
        json={"description": "new"},
    )
    assert resp.status_code == 200
    assert resp.json()["description"] == "new"
    assert resp.json()["amount"] == "100.00"


def test_get_transaction_not_found(client, setup):
    headers, _ = setup
    resp = client.get(f"/transactions/{uuid.uuid4()}", headers=headers)
    assert resp.status_code == 404


def test_delete_transaction(client, setup):
    headers, cat = setup
    tx = client.post(
        "/transactions",
        headers=headers,
        json={
            "category_uuid": cat["uuid"],
            "amount": "50.00",
            "transaction_date": "2026-01-03",
        },
    ).json()
    resp = client.delete(f"/transactions/{tx['uuid']}", headers=headers)
    assert resp.status_code == 204


def test_user_cannot_access_other_users_transaction(client, auth_headers, setup):
    headers, cat = setup
    tx = client.post(
        "/transactions",
        headers=headers,
        json={
            "category_uuid": cat["uuid"],
            "amount": "50.00",
            "transaction_date": "2026-01-03",
        },
    ).json()
    other_headers = auth_headers("other_tx@example.com")
    resp = client.get(f"/transactions/{tx['uuid']}", headers=other_headers)
    assert resp.status_code == 404
