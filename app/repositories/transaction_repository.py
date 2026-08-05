from uuid import UUID

from sqlalchemy import desc, func
from sqlalchemy.orm import Session, joinedload

from app.models.transaction import Transaction


class TransactionRepository:

    def __init__(self, db: Session):
        self.db = db

    def create(self, transaction: Transaction):
        self.db.add(transaction)
        self.db.commit()
        self.db.refresh(transaction)
        return transaction

    def update(self):
        self.db.commit()

    def delete(self, transaction: Transaction):
        self.db.delete(transaction)
        self.db.commit()

    def get_by_uuid(self, uuid: UUID):
        return (
            self.db.query(Transaction)
            .options(
                joinedload(Transaction.category)
            )
            .filter(Transaction.uuid == uuid)
            .first()
        )

    def _apply_filters(
        self,
        query,
        user_id: int,
        category_id: int | None = None,
        start_date=None,
        end_date=None,
        min_amount=None,
        max_amount=None,
    ):
        query = query.filter(Transaction.user_id == user_id)

        if category_id is not None:
            query = query.filter(Transaction.category_id == category_id)

        if start_date:
            query = query.filter(Transaction.transaction_date >= start_date)

        if end_date:
            query = query.filter(Transaction.transaction_date <= end_date)

        if min_amount is not None:
            query = query.filter(Transaction.amount >= min_amount)

        if max_amount is not None:
            query = query.filter(Transaction.amount <= max_amount)

        return query

    def count(self, **filters) -> int:
        query = self._apply_filters(
            self.db.query(Transaction.id),
            **filters,
        )
        return query.count()

    def get_all(
        self,
        user_id: int,
        category_id: int | None = None,
        start_date=None,
        end_date=None,
        min_amount=None,
        max_amount=None,
        sort: str = "newest",
        limit: int = 50,
        offset: int = 0,
    ):

        query = (
            self.db.query(Transaction)
            .options(
                joinedload(Transaction.category)
            )
        )

        query = self._apply_filters(
            query,
            user_id=user_id,
            category_id=category_id,
            start_date=start_date,
            end_date=end_date,
            min_amount=min_amount,
            max_amount=max_amount,
        )

        if sort == "oldest":
            query = query.order_by(Transaction.transaction_date)
        elif sort == "highest":
            query = query.order_by(desc(Transaction.amount))
        elif sort == "lowest":
            query = query.order_by(Transaction.amount)
        else:
            query = query.order_by(desc(Transaction.transaction_date))

        return query.limit(limit).offset(offset).all()
