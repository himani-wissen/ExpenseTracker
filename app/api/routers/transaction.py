from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.dependencies import get_db
from app.models.user import User
from app.schemas.transaction import (
    SortOrder,
    TransactionCreate,
    TransactionFilter,
    TransactionListResponse,
    TransactionResponse,
    TransactionUpdate,
)
from app.services.transaction_service import TransactionService

router = APIRouter(
    prefix="/transactions",
    tags=["Transactions"],
)


@router.post(
    "",
    response_model=TransactionResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_transaction(
    transaction: TransactionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return TransactionService(db).create_transaction(
        transaction,
        current_user,
    )


@router.get(
    "",
    response_model=TransactionListResponse,
)
def get_transactions(
    category_uuid: UUID | None = None,
    start_date: date | None = None,
    end_date: date | None = None,
    min_amount: float | None = Query(None, ge=0),
    max_amount: float | None = Query(None, ge=0),
    sort: SortOrder = SortOrder.newest,
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    filters = TransactionFilter(
        category_uuid=category_uuid,
        start_date=start_date,
        end_date=end_date,
        min_amount=min_amount,
        max_amount=max_amount,
        sort=sort,
        limit=limit,
        offset=offset,
    )

    return TransactionService(db).get_transactions(
        filters,
        current_user,
    )


@router.get(
    "/{uuid}",
    response_model=TransactionResponse,
)
def get_transaction(
    uuid: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return TransactionService(db).get_transaction(
        uuid,
        current_user,
    )


@router.put(
    "/{uuid}",
    response_model=TransactionResponse,
)
def update_transaction(
    uuid: UUID,
    transaction: TransactionUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return TransactionService(db).update_transaction(
        uuid,
        transaction,
        current_user,
    )


@router.delete(
    "/{uuid}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_transaction(
    uuid: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    TransactionService(db).delete_transaction(
        uuid,
        current_user,
    )
