from __future__ import annotations

import uuid as uuid_lib

from sqlalchemy import Boolean, ForeignKey, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB, UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.base_model import BaseModelMixin, TimestampMixin

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.user import User


class ReportSchedule(Base, BaseModelMixin, TimestampMixin):
    __tablename__ = "report_schedules"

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

    period: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    cron: Mapped[str] = mapped_column(
        String(120),
        nullable=False,
    )

    recipients: Mapped[list[str]] = mapped_column(
        JSONB,
        nullable=False,
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
    )

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "period",
            "cron",
            name="uq_report_schedules_user_period_cron",
        ),
    )

    user: Mapped["User"] = relationship(
        back_populates="report_schedules",
    )