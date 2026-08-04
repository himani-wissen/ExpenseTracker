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
    amount: Decimal = Field(gt=0)
    description: str | None = Field(
        default=None,
        max_length=255,
    )
    transaction_date: date


class TransactionUpdate(BaseModel):
    category_uuid: UUID
    amount: Decimal = Field(gt=0)
    description: str | None = Field(
        default=None,
        max_length=255,
    )
    transaction_date: date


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