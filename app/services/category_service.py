from app.exceptions.category import (
    CategoryAlreadyExistsException,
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

        existing = self.repository.get_by_name(
            current_user.id,
            data.name,
        )

        if existing:
            raise CategoryAlreadyExistsException(
                "Category already exists."
            )

        category = Category(
            user_id=current_user.id,
            name=data.name,
            type=data.type.value,
        )

        return self.repository.create(category)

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
            raise CategoryNotFoundException()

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

        duplicate = self.repository.get_by_name(
            current_user.id,
            data.name,
        )

        if duplicate and duplicate.id != category.id:
            raise CategoryAlreadyExistsException()

        category.name = data.name
        category.type = data.type.value

        self.repository.update()

        return category

    def delete_category(
        self,
        uuid,
        current_user: User,
    ):

        category = self.get_category(
            uuid,
            current_user,
        )

        self.repository.delete(category)