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
- **Reporting**: on-demand weekly/monthly/custom summaries (JSON + CSV download + email)
- **Scheduled reports**: automatic background report generation via APScheduler (started in the app lifespan)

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
| `SCHEDULER_ENABLED` | Enable the background APScheduler at app startup (default `true`) |
| `REPORT_DEFAULT_PERIOD` | Default report period (`weekly` / `monthly`) |
| `REPORT_DEFAULT_CRON` | Cron expression for the weekly report (default `0 8 * * mon`) |
| `REPORT_MONTHLY_CRON` | Cron expression for the monthly report (default `0 8 1 * *`) |
| `REPORT_DEFAULT_EMAILS` | Default recipients for scheduled reports (JSON list) |

## Reports & Scheduler

The application exposes on-demand report endpoints and an automatic background scheduler.

### Endpoints (all require a Bearer token)

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/reports/summary` | On-demand JSON summary. Query params: `period` (`weekly`/`monthly`/`custom`), `start_date`, `end_date`, `category_uuid`. |
| `GET` | `/reports/summary/csv` | Download the summary as a CSV file. |
| `POST` | `/reports/summary/email` | Generate and email the report. Query param `recipients` (repeatable). |
| `POST` | `/reports/schedule` | Schedule a recurring report. Body `{ "period": "weekly", "recipients": [...], "cron": "..." }`. |

### Example

```bash
# JSON summary for the current month
curl -X GET "http://localhost:8000/reports/summary?period=monthly" \
  -H "Authorization: Bearer <token>"

# Download a CSV report for a custom date range
curl -X GET "http://localhost:8000/reports/summary/csv?start_date=2026-01-01&end_date=2026-01-31" \
  -H "Authorization: Bearer <token>" --output report.csv

# Schedule a weekly report
curl -X POST "http://localhost:8000/reports/schedule" \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"period": "weekly", "recipients": ["user@example.com"]}'
```

The APScheduler background job is started automatically when the FastAPI app starts (via the lifespan) and shut down cleanly on exit. Set `SCHEDULER_ENABLED=false` to disable it.

## Demo-Day Email Checklist (Gmail or MailHog)

To make sure a scheduled report email is visible during demo:

1. Configure SMTP.
2. Validate SMTP from UI using **Reports & Email -> Check SMTP**.
3. Schedule a recurring job and confirm it appears in **Scheduled Jobs** with a `next_run_time`.

### Gmail SMTP (real email delivery)

Use these `.env` values:

```env
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USE_TLS=true
SMTP_USE_SSL=false
SMTP_USERNAME=your_gmail@gmail.com
SMTP_PASSWORD=your_16_char_google_app_password
SMTP_SENDER=your_gmail@gmail.com
```

Notes:
- Use a Google **App Password** (not your normal login password).
- 2-Step Verification must be enabled on the Google account.

### Optional startup autoschedule for demo

If you want the report job to be created automatically when the app boots:

```env
DEMO_REPORT_AUTOSCHEDULE_ENABLED=true
DEMO_REPORT_USER_ID=1
DEMO_REPORT_PERIOD=weekly
DEMO_REPORT_CRON=*/5 * * * *
DEMO_REPORT_RECIPIENTS=["your_gmail@gmail.com"]
```

For demo rehearsals, use a short cron like `*/5 * * * *` so email arrives quickly.
