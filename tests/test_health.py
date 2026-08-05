def test_health_live(client):
    resp = client.get("/health/live")
    assert resp.status_code == 200
    assert resp.json() == {"status": "alive"}


def test_health_ready_checks_db(client):
    """Ready endpoint should hit the DB (returns 200 if DB reachable)."""
    resp = client.get("/health/ready")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ready"}


def test_validation_error_returns_422(client):
    resp = client.post(
        "/auth/register",
        json={"full_name": "X", "email": "not-an-email", "password": "short"},
    )
    assert resp.status_code == 422
