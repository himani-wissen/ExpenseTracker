from decimal import Decimal
from pathlib import Path

from types import SimpleNamespace

from app.services.csv_service import generate_csv_report
from app.services.report_service import build_report


def test_build_report_totals_and_breakdown():
    transactions = [
        SimpleNamespace(
            amount=Decimal("10.00"),
            type="expense",
            category_name="Food",
        ),
        SimpleNamespace(
            amount=Decimal("20.00"),
            type="income",
            category_name="Salary",
        ),
        SimpleNamespace(
            amount=Decimal("5.00"),
            type="expense",
            category_name="Food",
        ),
    ]

    report = build_report(transactions, period="weekly")

    assert report["period"] == "weekly"
    assert report["total_income"] == Decimal("20.00")
    assert report["total_expenses"] == Decimal("15.00")
    assert report["net_balance"] == Decimal("5.00")
    assert report["category_breakdown"] == {
        "Food": Decimal("15.00"),
        "Salary": Decimal("20.00"),
    }


def test_generate_csv_report_writes_rows(tmp_path: Path):
    report = {
        "period": "weekly",
        "total_income": Decimal("20.00"),
        "total_expenses": Decimal("10.00"),
        "net_balance": Decimal("10.00"),
        "category_breakdown": {
            "Food": Decimal("10.00"),
        },
    }

    target = tmp_path / "report.csv"
    result = generate_csv_report(report, target)

    assert result == str(target)
    assert target.exists()

    rows = target.read_text(encoding="utf-8").splitlines()
    assert "metric,value" in rows
    assert "period,weekly" in rows
    assert "total_income,20.00" in rows
    assert "category,total" in rows
    assert "Food,10.00" in rows
