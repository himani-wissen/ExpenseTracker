from datetime import date, datetime
from decimal import Decimal
from enum import Enum
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class SortOrder(str, Enum):
    newest = "newest"
    oldest = "oldest"
    highest = "highest"
    lowest = "lowest"


class TransactionCreate(BaseModel):
    category_uuid: UUID
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    description: str | None = Field(
        default=None,
        max_length=255,
    )
    transaction_date: date


class TransactionUpdate(BaseModel):
    category_uuid: UUID | None = None
    amount: Decimal | None = Field(default=None, gt=0, max_digits=12, decimal_places=2)
    description: str | None = Field(
        default=None,
        max_length=255,
    )
    transaction_date: date | None = None


class TransactionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    uuid: UUID
    category_uuid: UUID
    category_name: str
    category_type: str

    amount: Decimal
    description: str | None
    transaction_date: date

    created_at: datetime
    updated_at: datetime


class TransactionFilter(BaseModel):
    category_uuid: UUID | None = None

    start_date: date | None = None
    end_date: date | None = None

    min_amount: Decimal | None = None
    max_amount: Decimal | None = None

    sort: SortOrder = SortOrder.newest

    limit: int = Field(default=50, ge=1, le=500)
    offset: int = Field(default=0, ge=0)


class TransactionListResponse(BaseModel):
    items: list[TransactionResponse]
    total: int
    limit: int
    offset: int
