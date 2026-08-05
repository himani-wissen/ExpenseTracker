from sqlalchemy.exc import IntegrityError

from app.exceptions import (
    CategoryAlreadyExistsException,
    CategoryInUseException,
    CategoryNotFoundException,
)
from app.models.category import Category
from app.models.user import User
from app.repositories.category_repository import CategoryRepository
from app.schemas.category import CategoryCreate, CategoryUpdate


class CategoryService:

    def __init__(self, db):
        self.repository = CategoryRepository(db)

    def create_category(
        self,
        data: CategoryCreate,
        current_user: User,
    ):

        name = data.name.strip().title()

        existing = self.repository.get_by_name(
            current_user.id,
            name,
            data.type.value,
        )

        if existing:
            raise CategoryAlreadyExistsException(
                "Category already exists."
            )

        category = Category(
            user_id=current_user.id,
            name=name,
            type=data.type.value,
        )

        try:
            return self.repository.create(category)
        except IntegrityError:
            raise CategoryAlreadyExistsException(
                "Category already exists."
            )

    def get_categories(self, current_user: User):
        return self.repository.get_all(current_user.id)

    def get_category(
        self,
        uuid,
        current_user: User,
    ):

        category = self.repository.get_by_uuid(uuid)

        if (
            not category
            or category.user_id != current_user.id
        ):
            raise CategoryNotFoundException(
                "Category not found."
            )

        return category

    def update_category(
        self,
        uuid,
        data: CategoryUpdate,
        current_user: User,
    ):

        category = self.get_category(
            uuid,
            current_user,
        )

        name = data.name.strip().title()

        duplicate = self.repository.get_by_name(
            current_user.id,
            name,
            data.type.value,
        )

        if duplicate and duplicate.id != category.id:
            raise CategoryAlreadyExistsException(
                "Category already exists."
            )

        category.name = name
        category.type = data.type.value

        try:
            return self.repository.update(category)
        except IntegrityError:
            raise CategoryAlreadyExistsException(
                "Category already exists."
            )

    def delete_category(
        self,
        uuid,
        current_user: User,
    ):

        category = self.get_category(
            uuid,
            current_user,
        )

        try:
            self.repository.delete(category)
        except IntegrityError:
            raise CategoryInUseException()
