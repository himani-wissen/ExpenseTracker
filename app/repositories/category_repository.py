from sqlalchemy.orm import Session
from uuid import UUID
from app.models.category import Category


class CategoryRepository:

    def __init__(self, db: Session):
        self.db = db

    def get_by_uuid(
        self,
        uuid: UUID,
):

        return (
            self.db.query(Category)
            .filter(Category.uuid == uuid)
            .first()
        )

    def create(self, category: Category):
        self.db.add(category)
        self.db.commit()
        self.db.refresh(category)
        return category

    def get_all(self, user_id: int):
        return (
            self.db.query(Category)
            .filter(Category.user_id == user_id)
            .order_by(Category.name)
            .all()
        )

    def get_by_uuid(self, uuid):
        return (
            self.db.query(Category)
            .filter(Category.uuid == uuid)
            .first()
        )

    def get_by_name(
        self,
        user_id: int,
        name: str,
        category_type: str,
    ):
        return (
            self.db.query(Category)
            .filter(
                Category.user_id == user_id,
                Category.name == name,
                Category.type == category_type,
            )
            .first()
        )

    def update(self, category: Category):
        self.db.commit()
        self.db.refresh(category)
        return category

    def delete(self, category: Category):
        self.db.delete(category)
        self.db.commit()