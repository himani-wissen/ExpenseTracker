from __future__ import annotations

from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.dependencies import get_current_user
from app.db.dependencies import get_db
from app.models.report_schedule import ReportSchedule
from app.models.user import User
from app.repositories.report_schedule_repository import ReportScheduleRepository
from app.schemas.report import (
    ReportPeriod,
    ReportScheduleRequest,
    ReportScheduleResponse,
    SMTPCheckResponse,
    ScheduledReportJob,
    ReportSummary,
)
from app.services.email_service import check_smtp_connection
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
    from app.main import scheduler_service

    scheduler = scheduler_service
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
    if not recipients:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No recipient emails configured. Provide recipients or set REPORT_DEFAULT_EMAILS.",
        )

    repository = ReportScheduleRepository(db)
    schedule = repository.get_by_user_period_cron(
        user_id=current_user.id,
        period=period,
        cron=cron,
    )

    if schedule:
        schedule.recipients = recipients
        schedule.is_active = True
        schedule = repository.update(schedule)
    else:
        schedule = repository.create(
            ReportSchedule(
                user_id=current_user.id,
                period=period,
                cron=cron,
                recipients=recipients,
                is_active=True,
            )
        )

    try:
        job = scheduler.schedule_report_job(
            cron_schedule=cron,
            recipients=recipients,
            user_id=current_user.id,
            period=period,
            output_dir=settings.REPORT_OUTPUT_DIR,
            job_id=scheduler.report_schedule_job_id(str(schedule.uuid)),
            replace_existing=True,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid cron expression: {exc}",
        ) from exc

    return ReportScheduleResponse(
        job_id=job.id,
        schedule_uuid=schedule.uuid,
        period=period,
        cron=cron,
        recipients=recipients,
    )


@router.get("/schedule/jobs", response_model=list[ScheduledReportJob])
def list_scheduled_reports(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List the current user's scheduled report jobs and their next run times."""
    from app.main import scheduler_service

    repository = ReportScheduleRepository(db)
    schedules = repository.get_active_by_user(current_user.id)

    jobs = []
    for schedule in schedules:
        job_id = scheduler_service.report_schedule_job_id(str(schedule.uuid))
        job = scheduler_service.get_job(job_id)

        jobs.append(
            ScheduledReportJob(
                job_id=job_id,
                schedule_uuid=schedule.uuid,
                period=schedule.period,
                cron=schedule.cron,
                next_run_time=job.next_run_time.isoformat() if job and job.next_run_time else None,
            )
        )

    return jobs


@router.delete("/schedule/{schedule_uuid}", status_code=status.HTTP_204_NO_CONTENT)
def delete_scheduled_report(
    schedule_uuid: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Deactivate and unschedule a recurring report for the current user."""
    from app.main import scheduler_service

    repository = ReportScheduleRepository(db)
    schedule = repository.get_by_uuid(schedule_uuid)
    if not schedule or schedule.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Scheduled report not found.",
        )

    repository.deactivate(schedule)

    job_id = scheduler_service.report_schedule_job_id(str(schedule.uuid))
    job = scheduler_service.get_job(job_id)
    if job:
        scheduler_service.remove_job(job_id)


@router.get("/smtp/check", response_model=SMTPCheckResponse)
def smtp_check(
    current_user: User = Depends(get_current_user),
):
    """Check SMTP connectivity/auth using configured settings (no email is sent)."""
    _ = current_user
    check_smtp_connection()
    return SMTPCheckResponse(
        ok=True,
        host=settings.SMTP_HOST,
        port=settings.SMTP_PORT,
        use_tls=settings.SMTP_USE_TLS,
        use_ssl=settings.SMTP_USE_SSL,
    )
