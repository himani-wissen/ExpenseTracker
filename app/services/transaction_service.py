from uuid import UUID

from app.exceptions import (
    InvalidCategoryException,
    TransactionNotFoundException,
)
from app.models.transaction import Transaction
from app.models.user import User
from app.repositories.category_repository import CategoryRepository
from app.repositories.transaction_repository import TransactionRepository
from app.schemas.transaction import (
    TransactionCreate,
    TransactionFilter,
    TransactionUpdate,
)


class TransactionService:

    def __init__(self, db):
        self.transaction_repository = TransactionRepository(db)
        self.category_repository = CategoryRepository(db)

    def _resolve_category(self, category_uuid, current_user: User):
        category = self.category_repository.get_by_uuid(category_uuid)

        if (
            not category
            or category.user_id != current_user.id
        ):
            raise InvalidCategoryException()

        return category

    def create_transaction(
        self,
        data: TransactionCreate,
        current_user: User,
    ):

        category = self._resolve_category(
            data.category_uuid,
            current_user,
        )

        transaction = Transaction(
            user_id=current_user.id,
            category_id=category.id,
            amount=data.amount,
            description=data.description,
            transaction_date=data.transaction_date,
        )

        return self.transaction_repository.create(
            transaction
        )

    def get_transactions(
        self,
        filters: TransactionFilter,
        current_user: User,
    ):

        category_id = None

        if filters.category_uuid:
            category = self._resolve_category(
                filters.category_uuid,
                current_user,
            )
            category_id = category.id

        filter_kwargs = dict(
            user_id=current_user.id,
            category_id=category_id,
            start_date=filters.start_date,
            end_date=filters.end_date,
            min_amount=filters.min_amount,
            max_amount=filters.max_amount,
        )

        total = self.transaction_repository.count(**filter_kwargs)

        items = self.transaction_repository.get_all(
            sort=filters.sort.value,
            limit=filters.limit,
            offset=filters.offset,
            **filter_kwargs,
        )

        return {
            "items": items,
            "total": total,
            "limit": filters.limit,
            "offset": filters.offset,
        }

    def get_transaction(
        self,
        uuid: UUID,
        current_user: User,
    ):

        transaction = (
            self.transaction_repository.get_by_uuid(uuid)
        )

        if (
            not transaction
            or transaction.user_id != current_user.id
        ):
            raise TransactionNotFoundException()

        return transaction

    def update_transaction(
        self,
        uuid: UUID,
        data: TransactionUpdate,
        current_user: User,
    ):

        transaction = self.get_transaction(
            uuid,
            current_user,
        )

        if data.category_uuid is not None:
            category = self._resolve_category(
                data.category_uuid,
                current_user,
            )
            transaction.category_id = category.id

        if data.amount is not None:
            transaction.amount = data.amount

        if data.description is not None:
            transaction.description = data.description

        if data.transaction_date is not None:
            transaction.transaction_date = data.transaction_date

        self.transaction_repository.update()

        return transaction

    def delete_transaction(
        self,
        uuid: UUID,
        current_user: User,
    ):

        transaction = self.get_transaction(
            uuid,
            current_user,
        )

        self.transaction_repository.delete(transaction)
