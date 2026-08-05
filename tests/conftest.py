import os

import pytest
from fastapi.testclient import TestClient

# Point the app at a dedicated test database BEFORE importing app modules.
# Set TEST_DATABASE_URL (e.g. postgresql://postgres:postgres@localhost:5432/expense_tracker_test)
# or fall back to a local postgres test db.
_TEST_DB_URL = os.getenv(
    "TEST_DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/expense_tracker_test",
)
os.environ["DATABASE_URL"] = _TEST_DB_URL
# Use a known-good secret so Settings() validates.
os.environ.setdefault("SECRET_KEY", "test_secret_key_that_is_at_least_32_chars_long")
os.environ.setdefault("ENVIRONMENT", "test")
os.environ.setdefault("DEBUG", "false")

# Now it's safe to import the app.
from app.main import app  # noqa: E402
from app.db.database import engine  # noqa: E402
from app.db.base import Base  # noqa: E402


@pytest.fixture(scope="session", autouse=True)
def create_test_schema():
    """Create all tables once for the test session."""
    Base.metadata.create_all(bind=engine)
    yield
    # Drop tables after the run to keep the test DB clean.
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(autouse=True)
def clear_test_data():
    """Clean the test database between individual tests."""
    from sqlalchemy import text

    with engine.begin() as conn:
        for table in reversed(Base.metadata.sorted_tables):
            conn.execute(text(f'TRUNCATE TABLE "{table.name}" RESTART IDENTITY CASCADE'))
    yield


@pytest.fixture()
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture()
def auth_headers(client):
    """Register a fresh user and return auth headers."""

    def _make(email: str = "tester@example.com", password: str = "Password@123"):
        resp = client.post(
            "/auth/register",
            json={
                "full_name": "Test User",
                "email": email,
                "password": password,
            },
        )
        assert resp.status_code == 201, resp.text
        login = client.post(
            "/auth/login",
            data={"username": email, "password": password},
        )
        assert login.status_code == 200, login.text
        token = login.json()["access_token"]
        return {"Authorization": f"Bearer {token}"}

    return _make
