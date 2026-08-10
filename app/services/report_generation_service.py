from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path
from uuid import UUID

from sqlalchemy.orm import Session, joinedload

from app.core.config import settings
from app.exceptions import InvalidCategoryException, InvalidDateRangeException
from app.models.transaction import Transaction
from app.models.user import User
from app.repositories.category_repository import CategoryRepository
from app.services.budget_service import BudgetService
from app.services.csv_service import generate_csv_report
from app.services.email_service import send_email_with_attachment
from app.services.report_service import build_report


class ReportGenerationService:
    """DB-backed report generation for a single user."""

    def __init__(self, db: Session):
        self.db = db
        self.category_repository = CategoryRepository(db)

    def _load_transactions(
        self,
        user: User,
        *,
        start_date: date | None = None,
        end_date: date | None = None,
        category_uuid: UUID | None = None,
    ) -> list[Transaction]:
        query = (
            self.db.query(Transaction)
            .options(joinedload(Transaction.category))
            .filter(Transaction.user_id == user.id)
        )

        if start_date:
            query = query.filter(Transaction.transaction_date >= start_date)
        if end_date:
            query = query.filter(Transaction.transaction_date <= end_date)
        if category_uuid:
            category = self.category_repository.get_by_uuid(category_uuid)
            if not category or category.user_id != user.id:
                raise InvalidCategoryException()
            query = query.filter(Transaction.category_id == category.id)

        return query.order_by(Transaction.transaction_date).all()

    def _resolve_date_range(
        self,
        period: str,
        custom_start: date | None,
        custom_end: date | None,
    ) -> tuple[date | None, date | None]:
        today = date.today()
        if period == "daily":
            return today, today
        if period == "weekly":
            monday = today - timedelta(days=today.weekday())
            return monday, today
        if period == "monthly":
            return today.replace(day=1), today
        # custom
        if custom_start and custom_end and custom_start > custom_end:
            raise InvalidDateRangeException()
        return custom_start, custom_end

    def generate_summary(
        self,
        user: User,
        *,
        start_date: date | None = None,
        end_date: date | None = None,
        category_uuid: UUID | None = None,
        period: str = "custom",
    ) -> dict[str, object]:
        start, end = self._resolve_date_range(period, start_date, end_date)
        transactions = self._load_transactions(
            user,
            start_date=start,
            end_date=end,
            category_uuid=category_uuid,
        )

        report = build_report(
            transactions,
            period=period,
            start_date=start,
            end_date=end,
        )
        report["start_date"] = start
        report["end_date"] = end

        # Include per-category budget status (month-to-date spending vs limit).
        budget_status = BudgetService(self.db).get_budget_status(user)
        report["budget_status"] = [
            status.model_dump() if hasattr(status, "model_dump") else status
            for status in budget_status
        ]

        return report

    def generate_csv(
        self,
        user: User,
        *,
        start_date: date | None = None,
        end_date: date | None = None,
        category_uuid: UUID | None = None,
        period: str = "custom",
        output_dir: str | Path | None = None,
    ) -> str:
        report = self.generate_summary(
            user,
            start_date=start_date,
            end_date=end_date,
            category_uuid=category_uuid,
            period=period,
        )

        if output_dir is None:
            output_dir = Path(settings.REPORT_OUTPUT_DIR)
        output_dir.mkdir(parents=True, exist_ok=True)

        filename = f"report-{user.id}-{period}-{date.today().isoformat()}.csv"
        path = Path(output_dir) / filename
        return generate_csv_report(report, path)

    def email_report(
        self,
        user: User,
        recipients: list[str],
        *,
        start_date: date | None = None,
        end_date: date | None = None,
        category_uuid: UUID | None = None,
        period: str = "custom",
    ) -> str:
        generated_path = self.generate_csv(
            user,
            start_date=start_date,
            end_date=end_date,
            category_uuid=category_uuid,
            period=period,
        )

        send_email_with_attachment(
            recipients,
            subject=f"Expense Tracker {period.title()} Report",
            body=f"Attached is your {period} expense report.",
            attachment_path=generated_path,
        )
        return generated_path
