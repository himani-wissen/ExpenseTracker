from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.dependencies import get_db
from app.exceptions.transactions import (
    InvalidCategoryException,
    TransactionNotFoundException,
)
from app.models.user import User
from app.schemas.transaction import (
    SortOrder,
    TransactionCreate,
    TransactionFilter,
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

    try:
        return TransactionService(db).create_transaction(
            transaction,
            current_user,
        )

    except InvalidCategoryException:
        raise HTTPException(
            status_code=400,
            detail="Invalid category",
        )


@router.get(
    "",
    response_model=list[TransactionResponse],
)
def get_transactions(
    category_uuid: UUID | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
    min_amount: float | None = Query(None, ge=0),
    max_amount: float | None = Query(None, ge=0),
    sort: SortOrder = SortOrder.newest,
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
    )

    try:
        return TransactionService(db).get_transactions(
            filters,
            current_user,
        )

    except InvalidCategoryException:
        raise HTTPException(
            status_code=400,
            detail="Invalid category",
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

    try:
        return TransactionService(db).get_transaction(
            uuid,
            current_user,
        )

    except TransactionNotFoundException:
        raise HTTPException(
            status_code=404,
            detail="Transaction not found",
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

    try:
        return TransactionService(db).update_transaction(
            uuid,
            transaction,
            current_user,
        )

    except TransactionNotFoundException:
        raise HTTPException(
            status_code=404,
            detail="Transaction not found",
        )

    except InvalidCategoryException:
        raise HTTPException(
            status_code=400,
            detail="Invalid category",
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

    try:
        TransactionService(db).delete_transaction(
            uuid,
            current_user,
        )

    except TransactionNotFoundException:
        raise HTTPException(
            status_code=404,
            detail="Transaction not found",
        )