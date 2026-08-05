class AppException(Exception):
    """Base exception for all application domain errors."""

    status_code = 500
    detail = "Internal server error."

    def __init__(self, message: str | None = None):
        self.detail = message or self.detail
        super().__init__(self.detail)


class UserAlreadyExistsException(AppException):
    status_code = 409
    detail = "Email is already registered."


class InvalidCredentialsException(AppException):
    status_code = 401
    detail = "Invalid email or password."


class UserInactiveException(AppException):
    status_code = 403
    detail = "User account is inactive."


class CategoryAlreadyExistsException(AppException):
    status_code = 409
    detail = "Category already exists."


class CategoryNotFoundException(AppException):
    status_code = 404
    detail = "Category not found."


class TransactionNotFoundException(AppException):
    status_code = 404
    detail = "Transaction not found."


class InvalidCategoryException(AppException):
    status_code = 400
    detail = "Invalid category."


class CategoryInUseException(AppException):
    status_code = 409
    detail = "Category is in use by transactions and cannot be deleted."
