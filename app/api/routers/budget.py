from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.dependencies import get_db
from app.models.user import User
from app.schemas.budget import (
    BudgetCreate,
    BudgetResponse,
    BudgetStatusListResponse,
    BudgetStatusResponse,
    BudgetUpdate,
)
from app.services.budget_service import BudgetService

router = APIRouter(
    prefix="/budgets",
    tags=["Budgets"],
)


@router.post(
    "",
    response_model=BudgetResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_budget(
    budget: BudgetCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return BudgetService(db).create_budget(
        budget,
        current_user,
    )


@router.get(
    "",
    response_model=list[BudgetResponse],
)
def get_budgets(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return BudgetService(db).get_budgets(current_user)


@router.get(
    "/status",
    response_model=list[BudgetStatusResponse],
)
def get_budget_status(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return BudgetService(db).get_budget_status(current_user)


@router.get(
    "/{uuid}",
    response_model=BudgetResponse,
)
def get_budget(
    uuid: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return BudgetService(db).get_budget(
        uuid,
        current_user,
    )


@router.put(
    "/{uuid}",
    response_model=BudgetResponse,
)
def update_budget(
    uuid: UUID,
    budget: BudgetUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return BudgetService(db).update_budget(
        uuid,
        budget,
        current_user,
    )


@router.delete(
    "/{uuid}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_budget(
    uuid: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    BudgetService(db).delete_budget(
        uuid,
        current_user,
    )
