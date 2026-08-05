from __future__ import annotations

from datetime import date
from pathlib import Path

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from app.core.config import settings
from app.db.session import SessionLocal
from app.models.transaction import Transaction
from app.services.csv_service import generate_csv_report
from app.services.email_service import send_email_with_attachment
from app.services.report_service import build_report


class SchedulerService:
    """Small APScheduler wrapper used for report automation prototypes."""

    def __init__(self) -> None:
        self.scheduler = BackgroundScheduler()

    def start(self) -> None:
        if not self.scheduler.running:
            self.scheduler.start()

    def shutdown(self) -> None:
        if self.scheduler.running:
            self.scheduler.shutdown()

    def add_job(self, func, *, trigger, **kwargs):
        return self.scheduler.add_job(func, trigger=trigger, **kwargs)

    def schedule_report_job(
        self,
        *,
        cron_schedule: str,
        recipients: list[str],
        user_id: int,
        smtp_host: str | None = None,
        smtp_port: int | None = None,
        sender: str | None = None,
        output_dir: str | Path | None = None,
    ):
        """Schedule a weekly report job that writes a CSV and sends it by email."""
        if output_dir is None:
            output_dir = Path(settings.REPORT_OUTPUT_DIR)
        else:
            output_dir = Path(output_dir)

        output_dir.mkdir(parents=True, exist_ok=True)
        trigger = CronTrigger.from_crontab(cron_schedule)

        def _job() -> str:
            with SessionLocal() as db:
                transactions = (
                    db.query(Transaction)
                    .filter(Transaction.user_id == user_id)
                    .all()
                )

            report = build_report(transactions, period="weekly")
            csv_path = output_dir / f"report-{user_id}-{date.today().isoformat()}.csv"
            generated_path = generate_csv_report(report, csv_path)

            send_email_with_attachment(
                recipients,
                subject="Expense Tracker Weekly Report",
                body="Attached is your latest weekly expense report.",
                attachment_path=generated_path,
                smtp_host=smtp_host or settings.SMTP_HOST,
                smtp_port=smtp_port or settings.SMTP_PORT,
                sender=sender or settings.SMTP_SENDER,
                username=settings.SMTP_USERNAME,
                password=settings.SMTP_PASSWORD,
                use_tls=settings.SMTP_USE_TLS,
                use_ssl=settings.SMTP_USE_SSL,
            )
            return generated_path

        return self.scheduler.add_job(
            _job,
            trigger=trigger,
        )
