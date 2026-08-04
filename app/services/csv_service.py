from __future__ import annotations

import csv
from pathlib import Path
from typing import Any


def generate_csv_report(report: dict[str, Any], output_path: str | Path) -> str:
    """Write a report summary to a CSV file and return the saved path."""
    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)

    with output_file.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["metric", "value"])
        writer.writerow(["period", report.get("period", "")])
        writer.writerow(["total_income", str(report.get("total_income", 0))])
        writer.writerow(["total_expenses", str(report.get("total_expenses", 0))])
        writer.writerow(["net_balance", str(report.get("net_balance", 0))])
        writer.writerow([])
        writer.writerow(["category", "total"])

        for category, total in report.get("category_breakdown", {}).items():
            writer.writerow([category, str(total)])

    return str(output_file)
