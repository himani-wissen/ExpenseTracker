# Expense Tracker Backend

A production-oriented FastAPI backend for tracking income and expenses.

## Tech Stack

- FastAPI
- PostgreSQL
- SQLAlchemy 2.0
- Alembic migrations
- JWT Authentication (python-jose)
- Structured logging (structlog + JSON)
- Docker / docker-compose

## Features

- User registration & login (bcrypt password hashing, JWT access tokens)
- JWT validation with configurable `issuer` and `audience`
- Category management (INCOME / EXPENSE) with per-user unique constraint
- Transaction CRUD with filtering, sorting, and **pagination**
- Case-insensitive email lookups
- Global exception handling (consistent error responses, DB constraint mapping)
- Request ID + structured request/response logging middleware
- Health endpoints: `/health/live`, `/health/ready`, and `/health`
- Built-in frontend UI served from the API
- Production-ready connection pooling

## Requirements

- Python 3.12+
- PostgreSQL

## Setup

```bash
# 1. Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment
cp .env.example .env
#   -> edit .env and set DATABASE_URL and SECRET_KEY (min 32 chars)

# 4. Run migrations
alembic upgrade head

# 5. Run the server
uvicorn app.main:app --reload
```

## Docker

```bash
docker compose up --build
```

## Tests

```bash
pytest
```

## UI entry point

Open the browser at http://127.0.0.1:8000/ to use the lightweight frontend.

## Environment-backed settings

Set SMTP and database values in the `.env` file before running the API or scheduler job.

## Database migration governance

Use Alembic against the same `DATABASE_URL` configured in `.env`:

```bash
alembic upgrade head
```

## Environment Variables

See `.env.example` for the full list. Key ones:

| Variable | Description |
|----------|-------------|
| `DATABASE_URL` | PostgreSQL connection string |
| `SECRET_KEY` | JWT signing key (required, min 32 chars) |
| `ALGORITHM` | JWT algorithm (default `HS256`) |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Access token lifetime |
| `JWT_LEEWAY_SECONDS` | Clock-skew tolerance for JWT |
| `JWT_ISSUER` / `JWT_AUDIENCE` | Optional JWT claims |
| `CORS_ORIGINS` | Allowed CORS origins (JSON list) |
| `DB_POOL_SIZE` / `DB_MAX_OVERFLOW` | Connection pool settings |
| `SMTP_HOST` | SMTP server host |
| `SMTP_PORT` | SMTP server port |
| `SMTP_USERNAME` | SMTP username |
| `SMTP_PASSWORD` | SMTP password |
| `SMTP_SENDER` | From address for email notifications |
| `REPORT_OUTPUT_DIR` | Directory for generated reports |
