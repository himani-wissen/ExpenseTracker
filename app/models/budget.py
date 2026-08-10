from __future__ import annotations

import uuid as uuid_lib
from decimal import Decimal

from sqlalchemy import ForeignKey, Numeric, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.base_model import BaseModelMixin, TimestampMixin

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.category import Category
    from app.models.user import User


class Budget(Base, BaseModelMixin, TimestampMixin):
    """A monthly spending limit for a single expense category of a user."""

    __tablename__ = "budgets"

    uuid: Mapped[uuid_lib.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        default=uuid_lib.uuid4,
        unique=True,
        nullable=False,
        index=True,
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    category_id: Mapped[int] = mapped_column(
        ForeignKey("categories.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    monthly_limit: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False,
    )

    __table_args__ = (
        # A user can only have one budget per category.
        UniqueConstraint(
            "user_id",
            "category_id",
            name="uq_budgets_user_category",
        ),
    )

    user: Mapped["User"] = relationship(
        back_populates="budgets",
    )

    category: Mapped["Category"] = relationship(
        back_populates="budget",
    )

    @property
    def category_uuid(self):
        return self.category.uuid

    @property
    def category_name(self):
        return self.category.name
