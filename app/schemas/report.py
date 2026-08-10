from __future__ import annotations

from datetime import date
from enum import Enum
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, Field


class ReportPeriod(str, Enum):
    weekly = "weekly"
    monthly = "monthly"
    custom = "custom"


class ReportSummary(BaseModel):
    period: str
    start_date: date | None = None
    end_date: date | None = None
    total_income: Decimal
    total_expenses: Decimal
    net_balance: Decimal
    category_breakdown: dict[str, Decimal]
    budget_status: list[dict] | None = None


class ReportScheduleRequest(BaseModel):
    period: ReportPeriod = ReportPeriod.weekly
    recipients: list[str] = Field(default_factory=list)
    cron: str | None = None


class ReportScheduleResponse(BaseModel):
    job_id: str
    period: str
    cron: str
    recipients: list[str]
