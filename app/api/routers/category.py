from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.dependencies import get_db
from app.exceptions.categories import (
    CategoryAlreadyExistsException,
    CategoryNotFoundException,
)
from app.models.user import User
from app.schemas.category import (
    CategoryCreate,
    CategoryResponse,
    CategoryUpdate,
)
from app.services.category_service import CategoryService

router = APIRouter(
    prefix="/categories",
    tags=["Categories"],
)


@router.post(
    "",
    response_model=CategoryResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_category(
    category: CategoryCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    service = CategoryService(db)

    try:
        return service.create_category(
            category,
            current_user,
        )

    except CategoryAlreadyExistsException as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc),
        )


@router.get(
    "",
    response_model=list[CategoryResponse],
)
def get_categories(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    return CategoryService(db).get_categories(
        current_user
    )


@router.get(
    "/{uuid}",
    response_model=CategoryResponse,
)
def get_category(
    uuid: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    try:
        return CategoryService(db).get_category(
            uuid,
            current_user,
        )

    except CategoryNotFoundException:
        raise HTTPException(
            status_code=404,
            detail="Category not found",
        )


@router.put(
    "/{uuid}",
    response_model=CategoryResponse,
)
def update_category(
    uuid: UUID,
    category: CategoryUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    try:
        return CategoryService(db).update_category(
            uuid,
            category,
            current_user,
        )

    except CategoryAlreadyExistsException:
        raise HTTPException(
            status_code=409,
            detail="Category already exists",
        )

    except CategoryNotFoundException:
        raise HTTPException(
            status_code=404,
            detail="Category not found",
        )


@router.delete(
    "/{uuid}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_category(
    uuid: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):

    try:
        CategoryService(db).delete_category(
            uuid,
            current_user,
        )

    except CategoryNotFoundException:
        raise HTTPException(
            status_code=404,
            detail="Category not found",
        )