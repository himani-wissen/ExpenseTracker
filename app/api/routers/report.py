from __future__ import annotations

from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.dependencies import get_current_user
from app.db.dependencies import get_db
from app.models.user import User
from app.schemas.report import (
    ReportPeriod,
    ReportScheduleRequest,
    ReportScheduleResponse,
    ReportSummary,
)
from app.services.report_generation_service import ReportGenerationService

router = APIRouter(
    prefix="/reports",
    tags=["Reports"],
)


@router.get("/summary", response_model=ReportSummary)
def get_report_summary(
    period: ReportPeriod = ReportPeriod.custom,
    start_date: date | None = None,
    end_date: date | None = None,
    category_uuid: UUID | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Generate an on-demand income/expense summary for the current user."""
    return ReportGenerationService(db).generate_summary(
        current_user,
        start_date=start_date,
        end_date=end_date,
        category_uuid=category_uuid,
        period=period.value,
    )


@router.get("/summary/csv")
def get_report_csv(
    period: ReportPeriod = ReportPeriod.custom,
    start_date: date | None = None,
    end_date: date | None = None,
    category_uuid: UUID | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Generate and download the report as a CSV file."""
    path = ReportGenerationService(db).generate_csv(
        current_user,
        start_date=start_date,
        end_date=end_date,
        category_uuid=category_uuid,
        period=period.value,
    )
    period_label = period.value
    return FileResponse(
        path,
        media_type="text/csv",
        filename=f"{period_label}-report.csv",
    )


@router.post("/summary/email", status_code=200)
def email_report(
    recipients: list[str] = Query(..., min_length=1),
    period: ReportPeriod = ReportPeriod.custom,
    start_date: date | None = None,
    end_date: date | None = None,
    category_uuid: UUID | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Generate a report and email it to the given recipients."""
    path = ReportGenerationService(db).email_report(
        current_user,
        recipients,
        start_date=start_date,
        end_date=end_date,
        category_uuid=category_uuid,
        period=period.value,
    )
    return {
        "message": "Report generated and emailed.",
        "path": path,
        "recipients": recipients,
    }


@router.post("/schedule", response_model=ReportScheduleResponse)
def schedule_report(
    request: ReportScheduleRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Schedule a recurring weekly/monthly report for the current user."""
    from app.services.scheduler_service import SchedulerService

    scheduler = SchedulerService()
    if not scheduler.running:
        scheduler.start()

    period = request.period.value
    if request.cron:
        cron = request.cron
    else:
        cron = (
            settings.REPORT_MONTHLY_CRON
            if period == "monthly"
            else settings.REPORT_DEFAULT_CRON
        )

    recipients = request.recipients or settings.REPORT_DEFAULT_EMAILS

    job = scheduler.schedule_report_job(
        cron_schedule=cron,
        recipients=recipients,
        user_id=current_user.id,
        period=period,
        output_dir=settings.REPORT_OUTPUT_DIR,
    )

    return ReportScheduleResponse(
        job_id=job.id,
        period=period,
        cron=cron,
        recipients=recipients,
    )
