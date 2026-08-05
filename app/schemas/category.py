from uuid import UUID
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class CategoryType(str, Enum):
    INCOME = "INCOME"
    EXPENSE = "EXPENSE"


class CategoryCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    type: CategoryType


class CategoryUpdate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    type: CategoryType


class CategoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    uuid: UUID
    name: str = Field(
        min_length=2,
        max_length=100,
    )
    type: CategoryType