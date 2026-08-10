from __future__ import annotations

from datetime import date
from pathlib import Path
from uuid import uuid4

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from app.core.config import settings
from app.core.logging import logger
from app.db.session import SessionLocal
from app.models.transaction import Transaction
from app.repositories.report_schedule_repository import ReportScheduleRepository
from app.services.budget_service import BudgetService
from app.services.csv_service import generate_csv_report
from app.services.email_service import send_email_with_attachment
from app.services.report_service import build_report


class SchedulerService:
    """APScheduler wrapper used to automate report generation in the background.

    The scheduler is started/shutdown as part of the FastAPI application
    lifespan so jobs run automatically without manual intervention.
    """

    def __init__(self) -> None:
        self.scheduler = BackgroundScheduler()

    @property
    def running(self) -> bool:
        return self.scheduler.running

    def start(self) -> None:
        if not self.scheduler.running:
            self.scheduler.start()
            logger.info(
                "scheduler_started",
                jobs=len(self.scheduler.get_jobs()),
            )

    def shutdown(self) -> None:
        if self.scheduler.running:
            self.scheduler.shutdown()
            logger.info("scheduler_shutdown")

    def add_job(self, func, *, trigger, **kwargs):
        return self.scheduler.add_job(func, trigger=trigger, **kwargs)

    def get_jobs(self):
        return self.scheduler.get_jobs()

    @staticmethod
    def report_schedule_job_id(schedule_uuid: str) -> str:
        return f"report-schedule-{schedule_uuid}"

    def get_job(self, job_id: str):
        return self.scheduler.get_job(job_id)

    def remove_job(self, job_id: str) -> None:
        self.scheduler.remove_job(job_id)

    def schedule_budget_alert_job(
        self,
        *,
        cron_schedule: str = "0 9 * * *",
    ):
        """Schedule a recurring job that emails users whose budgets are exceeded.

        Args:
            cron_schedule: A 5-field cron expression (default: daily at 09:00).
        """
        trigger = CronTrigger.from_crontab(cron_schedule)

        def _job() -> list[dict]:
            try:
                with SessionLocal() as db:
                    alerts = BudgetService(db).send_budget_alerts()
                sent = sum(1 for a in alerts if a.get("status") == "sent")
                failed = sum(1 for a in alerts if a.get("status") == "failed")
                logger.info(
                    "budget_alert_job_completed",
                    sent=sent,
                    failed=failed,
                )
                return alerts
            except Exception:
                logger.exception("budget_alert_job_failed")
                raise

        return self.scheduler.add_job(
            _job,
            trigger=trigger,
            max_instances=1,
            coalesce=True,
            misfire_grace_time=3600,
        )

    def schedule_report_job(
        self,
        *,
        cron_schedule: str,
        recipients: list[str],
        user_id: int,
        period: str = "weekly",
        job_id: str | None = None,
        replace_existing: bool = False,
        smtp_host: str | None = None,
        smtp_port: int | None = None,
        sender: str | None = None,
        output_dir: str | Path | None = None,
    ):
        """Schedule a recurring report job that writes a CSV and emails it.

        Args:
            cron_schedule: A 5-field cron expression (e.g. ``"0 8 * * mon"``).
            recipients: List of email addresses to send the report to.
            user_id: The user whose transactions are summarized.
            period: ``"weekly"`` or ``"monthly"`` — used for the report label.
            smtp_host / smtp_port / sender: Optional SMTP overrides.
            output_dir: Where generated CSV files are written.
        """
        if output_dir is None:
            output_dir = Path(settings.REPORT_OUTPUT_DIR)
        else:
            output_dir = Path(output_dir)

        output_dir.mkdir(parents=True, exist_ok=True)
        trigger = CronTrigger.from_crontab(cron_schedule)

        def _job() -> str:
            try:
                with SessionLocal() as db:
                    transactions = (
                        db.query(Transaction)
                        .filter(Transaction.user_id == user_id)
                        .all()
                    )

                report = build_report(transactions, period=period)
                csv_path = output_dir / f"report-{user_id}-{date.today().isoformat()}.csv"
                generated_path = generate_csv_report(report, csv_path)

                send_email_with_attachment(
                    recipients,
                    subject=f"Expense Tracker {period.title()} Report",
                    body=f"Attached is your latest {period} expense report.",
                    attachment_path=generated_path,
                    smtp_host=smtp_host or settings.SMTP_HOST,
                    smtp_port=smtp_port or settings.SMTP_PORT,
                    sender=sender or settings.SMTP_SENDER,
                    username=settings.SMTP_USERNAME,
                    password=settings.SMTP_PASSWORD,
                    use_tls=settings.SMTP_USE_TLS,
                    use_ssl=settings.SMTP_USE_SSL,
                )
                logger.info(
                    "report_job_success",
                    user_id=user_id,
                    period=period,
                    path=generated_path,
                )
                return generated_path
            except Exception:
                logger.exception(
                    "report_job_failed",
                    user_id=user_id,
                    period=period,
                )
                raise

        resolved_job_id = job_id or f"report-{user_id}-{period}-{uuid4().hex[:8]}"

        return self.scheduler.add_job(
            _job,
            id=resolved_job_id,
            name=f"report:user={user_id}:period={period}",
            trigger=trigger,
            replace_existing=replace_existing,
            max_instances=1,
            coalesce=True,
            misfire_grace_time=3600,
        )

    def load_persisted_report_jobs(self) -> int:
        """Load active report schedules from DB into APScheduler.

        Returns:
            Number of schedules successfully loaded.
        """
        loaded = 0

        with SessionLocal() as db:
            schedules = ReportScheduleRepository(db).get_all_active()

        for schedule in schedules:
            try:
                self.schedule_report_job(
                    cron_schedule=schedule.cron,
                    recipients=schedule.recipients,
                    user_id=schedule.user_id,
                    period=schedule.period,
                    output_dir=settings.REPORT_OUTPUT_DIR,
                    job_id=self.report_schedule_job_id(str(schedule.uuid)),
                    replace_existing=True,
                )
                loaded += 1
            except ValueError as exc:
                logger.warning(
                    "persisted_report_job_invalid_cron",
                    schedule_uuid=str(schedule.uuid),
                    cron=schedule.cron,
                    error=str(exc),
                )

        logger.info("persisted_report_jobs_loaded", count=loaded)
        return loaded
