from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # --- App ---
    APP_NAME: str = "Expense Tracker API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    ENVIRONMENT: str = "development"
    APP_ENV: str = "development"

    # --- Database ---
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/expense_tracker"

    # --- Auth ---
    SECRET_KEY: str = Field(default="development-secret-key-change-me-1234567890", min_length=32)
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    JWT_LEEWAY_SECONDS: int = 30
    # Optional issuer/audience claims for JWT (set in production)
    JWT_ISSUER: str | None = None
    JWT_AUDIENCE: str | None = None

    # --- CORS ---
    CORS_ORIGINS: list[str] = ["http://localhost:3000"]

    # --- Connection pool ---
    DB_POOL_SIZE: int = 10
    DB_MAX_OVERFLOW: int = 20
    DB_POOL_TIMEOUT: int = 30
    DB_POOL_RECYCLE: int = 1800

    # --- SMTP / email reports ---
    SMTP_HOST: str = "localhost"
    SMTP_PORT: int = 25
    SMTP_USERNAME: str | None = None
    SMTP_PASSWORD: str | None = None
    SMTP_SENDER: str = "noreply@expense-tracker.local"
    SMTP_USE_TLS: bool = False
    SMTP_USE_SSL: bool = False

    REPORT_OUTPUT_DIR: str = "./reports"

    # --- Scheduler / background reports ---
    SCHEDULER_ENABLED: bool = True
    REPORT_DEFAULT_PERIOD: str = "weekly"
    REPORT_DEFAULT_CRON: str = "0 8 * * mon"  # Mondays 08:00
    REPORT_MONTHLY_CRON: str = "0 8 1 * *"  # 1st of month 08:00
    REPORT_DEFAULT_EMAILS: list[str] = []
    DEMO_REPORT_AUTOSCHEDULE_ENABLED: bool = False
    DEMO_REPORT_USER_ID: int | None = None
    DEMO_REPORT_PERIOD: str = "weekly"
    DEMO_REPORT_CRON: str = "0 9 * * *"
    DEMO_REPORT_RECIPIENTS: list[str] = []

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        env_prefix="",
    )


settings = Settings()
