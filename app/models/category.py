from __future__ import annotations

import uuid as uuid_lib

from sqlalchemy import Enum, ForeignKey, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.base_model import BaseModelMixin, TimestampMixin

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.budget import Budget
    from app.models.transaction import Transaction
    from app.models.user import User


class Category(Base, BaseModelMixin, TimestampMixin):
    __tablename__ = "categories"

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

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    type: Mapped[str] = mapped_column(
        Enum(
            "INCOME",
            "EXPENSE",
            name="category_type",
            native_enum=True,
        ),
        nullable=False,
    )

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "name",
            "type",
            name="uq_categories_user_name_type",
        ),
    )

    transactions: Mapped[list["Transaction"]] = relationship(
        back_populates="category",
    )

    budget: Mapped["Budget | None"] = relationship(
        back_populates="category",
        uselist=False,
        cascade="all, delete-orphan",
    )

    user: Mapped["User"] = relationship(
        back_populates="categories",
    )
