class TransactionNotFoundException(Exception):
    """Raised when transaction is not found."""
    pass


class InvalidCategoryException(Exception):
    """Raised when category is invalid."""
    pass