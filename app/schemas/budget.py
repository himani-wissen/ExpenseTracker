from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class BudgetCreate(BaseModel):
    category_uuid: UUID
    monthly_limit: Decimal = Field(gt=0, max_digits=12, decimal_places=2)


class BudgetUpdate(BaseModel):
    monthly_limit: Decimal = Field(gt=0, max_digits=12, decimal_places=2)


class BudgetResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    uuid: UUID
    category_uuid: UUID
    category_name: str
    monthly_limit: Decimal
    created_at: datetime
    updated_at: datetime


class BudgetStatusResponse(BaseModel):
    """Per-category budget status with month-to-date spending."""

    budget_uuid: UUID | None = None
    category_uuid: UUID
    category_name: str
    monthly_limit: Decimal | None = None
    spent: Decimal = Decimal("0")
    remaining: Decimal | None = None
    percent_used: Decimal = Decimal("0")
    over_budget: bool = False


class BudgetStatusListResponse(BaseModel):
    items: list[BudgetStatusResponse]
    total_budgeted: int
    total_over_budget: int
