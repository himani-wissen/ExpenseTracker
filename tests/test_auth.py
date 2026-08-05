def test_register_success(client):
    resp = client.post(
        "/auth/register",
        json={
            "full_name": "Alice",
            "email": "alice@example.com",
            "password": "StrongPass@1",
        },
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["email"] == "alice@example.com"
    assert "password" not in body


def test_register_duplicate_email_conflict(client):
    payload = {
        "full_name": "Bob",
        "email": "bob@example.com",
        "password": "StrongPass@1",
    }
    assert client.post("/auth/register", json=payload).status_code == 201
    resp = client.post("/auth/register", json=payload)
    assert resp.status_code == 409
    assert "already registered" in resp.json()["detail"]


def test_register_email_case_insensitive_conflict(client):
    """Registering same email with different case returns 409."""
    payload = {
        "full_name": "Casey",
        "email": "casey@example.com",
        "password": "StrongPass@1",
    }
    assert client.post("/auth/register", json=payload).status_code == 201
    dup = dict(payload, email="CASEY@example.com")
    assert client.post("/auth/register", json=dup).status_code == 409


def test_login_form_returns_token(client):
    client.post(
        "/auth/register",
        json={
            "full_name": "Dan",
            "email": "dan@example.com",
            "password": "StrongPass@1",
        },
    )
    resp = client.post(
        "/auth/login",
        data={"username": "dan@example.com", "password": "StrongPass@1"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]


def test_login_wrong_password(client):
    client.post(
        "/auth/register",
        json={
            "full_name": "Eve",
            "email": "eve@example.com",
            "password": "StrongPass@1",
        },
    )
    resp = client.post(
        "/auth/login",
        data={"username": "eve@example.com", "password": "wrongpass"},
    )
    assert resp.status_code == 401


def test_login_uppercase_email(client):
    """Login with uppercase email should still work (case-insensitive lookup)."""
    client.post(
        "/auth/register",
        json={
            "full_name": "Frank",
            "email": "frank@example.com",
            "password": "StrongPass@1",
        },
    )
    resp = client.post(
        "/auth/login",
        data={"username": "FRANK@example.com", "password": "StrongPass@1"},
    )
    assert resp.status_code == 200


def test_protected_route_requires_token(client):
    resp = client.get("/categories")
    assert resp.status_code == 401


def test_protected_route_invalid_token(client):
    resp = client.get("/categories", headers={"Authorization": "Bearer not.a.token"})
    assert resp.status_code == 401


def test_protected_route_malformed_uuid_sub(client):
    """A token whose sub is not a UUID should yield 401, not 500."""
    from app.core.security import create_access_token

    token = create_access_token("not-a-valid-uuid")
    resp = client.get("/categories", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 401
