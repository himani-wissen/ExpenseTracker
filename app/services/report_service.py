from __future__ import annotations

from collections import defaultdict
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


def build_report(
    transactions: Iterable[Transaction],
    *,
    period: str = "weekly",
) -> dict[str, object]:
    """Build a simple expense/income summary from a transaction collection."""
    income_total = Decimal("0")
    expense_total = Decimal("0")
    category_totals: dict[str, Decimal] = defaultdict(lambda: Decimal("0"))

    for transaction in transactions:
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
