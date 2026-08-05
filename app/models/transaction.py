from __future__ import annotations

import uuid as uuid_lib
from datetime import date
from decimal import Decimal

from sqlalchemy import Date, ForeignKey, Index, Numeric, String
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.base_model import BaseModelMixin, TimestampMixin

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.category import Category
    from app.models.user import User
class Transaction(Base, BaseModelMixin, TimestampMixin):
    __tablename__ = "transactions"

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
        ForeignKey("categories.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    amount: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False,
    )

    description: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    transaction_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
        index=True,
    )

    __table_args__ = (
        # Composite index for common filtered/sorted queries
        Index(
            "ix_transactions_user_date",
            "user_id",
            "transaction_date",
        ),
    )

    user: Mapped["User"] = relationship(
        back_populates="transactions",
    )

    category: Mapped["Category"] = relationship(
        back_populates="transactions",
    )

    @property
    def category_uuid(self):
        return self.category.uuid

    @property
    def category_name(self):
        return self.category.name

    @property
    def category_type(self):
        return self.category.type
