from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.routers.auth import router as auth_router
from app.api.routers.budget import router as budget_router
from app.api.routers.category import router as category_router
from app.api.routers.report import router as report_router
from app.api.routers.transaction import router as transaction_router
from app.core.config import settings
from app.core.logging import logger, setup_logging
from app.middleware.request_logging import RequestLoggingMiddleware
from app.exceptions.handlers import register_exception_handlers
from app.services.scheduler_service import SchedulerService

setup_logging()

scheduler_service = SchedulerService()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Ensure all tables (including budgets) exist before serving requests.
    # `create_all` is idempotent and safe to run on every startup.
    from app.db.base import Base
    from app.db.database import engine
    import app.models  # noqa: F401 - registers all models (User, Category, Transaction, Budget)

    Base.metadata.create_all(bind=engine)

    if settings.SCHEDULER_ENABLED:
        scheduler_service.start()
        # Schedule the recurring over-budget alert job (daily) so it runs
        # automatically as part of the app lifecycle.
        scheduler_service.schedule_budget_alert_job()
        logger.info("scheduler_started_from_lifespan")
    yield
    scheduler_service.shutdown()


BASE_DIR = Path(__file__).resolve().parent
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    debug=settings.DEBUG,
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request logging
app.add_middleware(RequestLoggingMiddleware)

# Exception handlers
register_exception_handlers(app)

app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")
app.include_router(auth_router)
app.include_router(category_router)
app.include_router(transaction_router)
app.include_router(report_router)
app.include_router(budget_router)


@app.get("/")
def root() -> FileResponse:
    return FileResponse(BASE_DIR / "templates" / "index.html")


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/health/live")
def health_live():
    return {"status": "alive"}


@app.get("/health/ready")
def health_ready():
    from sqlalchemy import text
    from app.db.database import engine

    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
    return {"status": "ready"}
