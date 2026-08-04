from __future__ import annotations
from app.models.transaction import Transaction
import uuid

from sqlalchemy import Enum, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.base_model import BaseModelMixin, TimestampMixin


class Category(Base, BaseModelMixin, TimestampMixin):
    __tablename__ = "categories"

    uuid: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        default=uuid.uuid4,
        unique=True,
        nullable=False,
        index=True,
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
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
        ),
        nullable=False,
    )
    transactions: Mapped[list["Transaction"]] = relationship(
        back_populates="category",
    )
    user: Mapped["User"] = relationship(
        back_populates="categories",
    )
@property
def category_uuid(self):
    return self.uuid