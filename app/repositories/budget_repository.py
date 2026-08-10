from uuid import UUID

from sqlalchemy.orm import Session, joinedload

from app.models.budget import Budget


class BudgetRepository:

    def __init__(self, db: Session):
        self.db = db

    def create(self, budget: Budget):
        self.db.add(budget)
        self.db.commit()
        self.db.refresh(budget)
        return budget

    def update(self, budget: Budget):
        self.db.commit()
        self.db.refresh(budget)
        return budget

    def delete(self, budget: Budget):
        self.db.delete(budget)
        self.db.commit()

    def get_by_uuid(self, uuid: UUID):
        return (
            self.db.query(Budget)
            .options(joinedload(Budget.category))
            .filter(Budget.uuid == uuid)
            .first()
        )

    def get_by_category(self, user_id: int, category_id: int):
        return (
            self.db.query(Budget)
            .filter(
                Budget.user_id == user_id,
                Budget.category_id == category_id,
            )
            .first()
        )

    def get_all(self, user_id: int):
        return (
            self.db.query(Budget)
            .options(joinedload(Budget.category))
            .filter(Budget.user_id == user_id)
            .all()
        )
