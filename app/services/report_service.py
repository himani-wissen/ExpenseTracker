from __future__ import annotations

from collections import defaultdict
from datetime import date
from decimal import Decimal
from typing import Iterable

from app.models.transaction import Transaction


def _get_transaction_type(transaction: Transaction) -> str:
    if hasattr(transaction, "type"):
        return str(transaction.type).lower()

    category_type = getattr(getattr(transaction, "category", None), "type", None)
    if category_type is not None:
        return str(category_type).lower()

    category_type = getattr(transaction, "category_type", None)
    if category_type is not None:
        return str(category_type).lower()

    return "expense"


def _matches_filters(
    transaction: Transaction,
    *,
    start_date: date | None = None,
    end_date: date | None = None,
    category_id: int | None = None,
    category_type: str | None = None,
) -> bool:
    tx_date = getattr(transaction, "transaction_date", None)
    if tx_date is not None:
        if start_date and tx_date < start_date:
            return False
        if end_date and tx_date > end_date:
            return False

    if category_id is not None:
        tx_category_id = getattr(transaction, "category_id", None)
        if tx_category_id is not None and tx_category_id != category_id:
            return False

    if category_type is not None:
        tx_type = _get_transaction_type(transaction)
        if tx_type.lower() != str(category_type).lower():
            return False

    return True


def build_report(
    transactions: Iterable[Transaction],
    *,
    period: str = "weekly",
    start_date: date | None = None,
    end_date: date | None = None,
    category_id: int | None = None,
    category_type: str | None = None,
) -> dict[str, object]:
    """Build an income/expense summary from a transaction collection.

    Filtering is optional and applied in-memory so callers can reuse the same
    function for weekly/monthly reporting, date-range report generation, and
    category-specific breakdowns.
    """
    income_total = Decimal("0")
    expense_total = Decimal("0")
    category_totals: dict[str, Decimal] = defaultdict(lambda: Decimal("0"))

    for transaction in transactions:
        if not _matches_filters(
            transaction,
            start_date=start_date,
            end_date=end_date,
            category_id=category_id,
            category_type=category_type,
        ):
            continue

        amount = Decimal(str(transaction.amount))
        category_name = getattr(transaction, "category_name", None) or "Unknown"
        transaction_type = _get_transaction_type(transaction)

        if transaction_type == "income":
            income_total += amount
        else:
            expense_total += amount

        category_totals[category_name] += amount

    net_balance = income_total - expense_total

    return {
        "period": period,
        "total_income": income_total,
        "total_expenses": expense_total,
        "net_balance": net_balance,
        "category_breakdown": {
            category: total for category, total in sorted(category_totals.items())
        },
    }
