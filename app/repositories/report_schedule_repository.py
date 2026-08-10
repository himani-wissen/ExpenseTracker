from __future__ import annotations

from uuid import UUID

from sqlalchemy.orm import Session

from app.models.report_schedule import ReportSchedule


class ReportScheduleRepository:

    def __init__(self, db: Session):
        self.db = db

    def get_by_user_period_cron(
        self,
        *,
        user_id: int,
        period: str,
        cron: str,
    ) -> ReportSchedule | None:
        return (
            self.db.query(ReportSchedule)
            .filter(
                ReportSchedule.user_id == user_id,
                ReportSchedule.period == period,
                ReportSchedule.cron == cron,
            )
            .first()
        )

    def get_active_by_user(self, user_id: int) -> list[ReportSchedule]:
        return (
            self.db.query(ReportSchedule)
            .filter(
                ReportSchedule.user_id == user_id,
                ReportSchedule.is_active.is_(True),
            )
            .all()
        )

    def get_all_active(self) -> list[ReportSchedule]:
        return (
            self.db.query(ReportSchedule)
            .filter(ReportSchedule.is_active.is_(True))
            .all()
        )

    def get_by_uuid(self, uuid: UUID) -> ReportSchedule | None:
        return (
            self.db.query(ReportSchedule)
            .filter(ReportSchedule.uuid == uuid)
            .first()
        )

    def create(self, schedule: ReportSchedule) -> ReportSchedule:
        self.db.add(schedule)
        self.db.commit()
        self.db.refresh(schedule)
        return schedule

    def update(self, schedule: ReportSchedule) -> ReportSchedule:
        self.db.commit()
        self.db.refresh(schedule)
        return schedule

    def deactivate(self, schedule: ReportSchedule) -> ReportSchedule:
        schedule.is_active = False
        self.db.commit()
        self.db.refresh(schedule)
        return schedule