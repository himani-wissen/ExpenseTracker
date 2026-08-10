from datetime import date
from decimal import Decimal
from uuid import UUID

from sqlalchemy import func
from sqlalchemy.orm import joinedload

from app.core.logging import logger
from app.exceptions import (
    BudgetAlreadyExistsException,
    BudgetNotFoundException,
    InvalidBudgetException,
    InvalidCategoryException,
)
from app.models.budget import Budget
from app.models.category import Category
from app.models.transaction import Transaction
from app.models.user import User
from app.repositories.budget_repository import BudgetRepository
from app.repositories.category_repository import CategoryRepository
from app.schemas.budget import (
    BudgetCreate,
    BudgetStatusResponse,
    BudgetUpdate,
)
from app.services.email_service import send_email


class BudgetService:

    def __init__(self, db):
        self.db = db
        self.budget_repository = BudgetRepository(db)
        self.category_repository = CategoryRepository(db)

    def _resolve_expense_category(self, category_uuid: UUID, current_user: User) -> Category:
        category = self.category_repository.get_by_uuid(category_uuid)

        if not category or category.user_id != current_user.id:
            raise InvalidCategoryException()

        if category.type != "EXPENSE":
            raise InvalidBudgetException()

        return category

    def _get_budget(self, uuid: UUID, current_user: User) -> Budget:
        budget = self.budget_repository.get_by_uuid(uuid)

        if not budget or budget.user_id != current_user.id:
            raise BudgetNotFoundException()

        return budget

    def create_budget(
        self,
        data: BudgetCreate,
        current_user: User,
    ):
        category = self._resolve_expense_category(
            data.category_uuid,
            current_user,
        )

        existing = self.budget_repository.get_by_category(
            current_user.id,
            category.id,
        )

        if existing:
            raise BudgetAlreadyExistsException()

        budget = Budget(
            user_id=current_user.id,
            category_id=category.id,
            monthly_limit=data.monthly_limit,
        )

        return self.budget_repository.create(budget)

    def get_budgets(self, current_user: User):
        return self.budget_repository.get_all(current_user.id)

    def get_budget(self, uuid: UUID, current_user: User):
        return self._get_budget(uuid, current_user)

    def update_budget(
        self,
        uuid: UUID,
        data: BudgetUpdate,
        current_user: User,
    ):
        budget = self._get_budget(uuid, current_user)
        budget.monthly_limit = data.monthly_limit
        return self.budget_repository.update(budget)

    def delete_budget(self, uuid: UUID, current_user: User):
        budget = self._get_budget(uuid, current_user)
        self.budget_repository.delete(budget)

    def _month_to_date_spent(self, user_id: int, category_id: int) -> Decimal:
        today = date.today()
        first_of_month = today.replace(day=1)

        total = (
            self.db.query(func.coalesce(func.sum(Transaction.amount), 0))
            .join(Category, Transaction.category_id == Category.id)
            .filter(
                Transaction.user_id == user_id,
                Transaction.category_id == category_id,
                Category.type == "EXPENSE",
                Transaction.transaction_date >= first_of_month,
                Transaction.transaction_date <= today,
            )
            .scalar()
        )

        return Decimal(str(total or 0))

    def get_budget_status(
        self,
        current_user: User,
    ) -> list[BudgetStatusResponse]:
        budgets = self.budget_repository.get_all(current_user.id)
        results: list[BudgetStatusResponse] = []

        for budget in budgets:
            spent = self._month_to_date_spent(
                current_user.id,
                budget.category_id,
            )
            limit = budget.monthly_limit
            remaining = limit - spent
            percent = (spent / limit * Decimal("100")).quantize(Decimal("0.01")) if limit else Decimal("0")

            results.append(
                BudgetStatusResponse(
                    budget_uuid=budget.uuid,
                    category_uuid=budget.category_uuid,
                    category_name=budget.category_name,
                    monthly_limit=limit,
                    spent=spent,
                    remaining=remaining,
                    percent_used=percent,
                    over_budget=spent > limit,
                )
            )

        return results

    def check_over_budget(self, current_user: User) -> list[BudgetStatusResponse]:
        """Return only budgets that are currently over their monthly limit."""
        return [status for status in self.get_budget_status(current_user) if status.over_budget]

    def get_all_over_budget_statuses(self) -> dict[int, list[BudgetStatusResponse]]:
        """Return over-budget statuses grouped by user_id for all users.

        Used by the background alert job to find every user whose budget has
        been exceeded, without requiring a per-user request.
        """
        budgets = (
            self.db.query(Budget)
            .options(joinedload(Budget.category))
            .all()
        )
        grouped: dict[int, list[BudgetStatusResponse]] = {}

        for budget in budgets:
            spent = self._month_to_date_spent(budget.user_id, budget.category_id)
            limit = budget.monthly_limit
            if spent <= limit:
                continue
            remaining = limit - spent
            percent = (
                (spent / limit * Decimal("100")).quantize(Decimal("0.01"))
                if limit
                else Decimal("0")
            )
            grouped.setdefault(budget.user_id, []).append(
                BudgetStatusResponse(
                    budget_uuid=budget.uuid,
                    category_uuid=budget.category_uuid,
                    category_name=budget.category_name,
                    monthly_limit=limit,
                    spent=spent,
                    remaining=remaining,
                    percent_used=percent,
                    over_budget=True,
                )
            )

        return grouped

    @staticmethod
    def _build_alert_body(overviews: list[BudgetStatusResponse]) -> str:
        lines = [
            "Hello,",
            "",
            "One or more of your expense categories have exceeded their monthly budget:",
            "",
        ]
        for overview in overviews:
            lines.append(
                f"- {overview.category_name}: "
                f"${overview.spent} spent of ${overview.monthly_limit} "
                f"({overview.percent_used}% of budget)"
            )
        lines.extend(
            [
                "",
                "Consider reviewing your spending for these categories.",
                "",
                "— Expense Tracker",
            ]
        )
        return "\n".join(lines)

    def send_budget_alerts(self) -> list[dict]:
        """Email every user whose expense category has exceeded its budget.

        Returns a list of dicts describing each alert that was sent (or attempted).
        """
        sent: list[dict] = []
        grouped = self.get_all_over_budget_statuses()

        for user_id, overviews in grouped.items():
            user = self.db.query(User).filter(User.id == user_id).first()
            if not user or not user.is_active:
                continue

            recipients = [user.email]
            subject = "Expense Tracker: Budget Alert — you exceeded a budget"
            body = self._build_alert_body(overviews)

            try:
                send_email(
                    recipients,
                    subject=subject,
                    body=body,
                )
                sent.append(
                    {
                        "user_id": user_id,
                        "email": user.email,
                        "categories": [o.category_name for o in overviews],
                        "status": "sent",
                    }
                )
                logger.info(
                    "budget_alert_sent",
                    user_id=user_id,
                    categories=[o.category_name for o in overviews],
                )
            except Exception as exc:  # noqa: BLE001 - alert failures must not crash the job
                logger.exception(
                    "budget_alert_failed",
                    user_id=user_id,
                    error=repr(exc),
                )
                sent.append(
                    {
                        "user_id": user_id,
                        "email": user.email,
                        "categories": [o.category_name for o in overviews],
                        "status": "failed",
                    }
                )

        return sent

