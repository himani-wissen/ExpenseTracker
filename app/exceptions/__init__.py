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


class InvalidAmountException(AppException):
    status_code = 400
    detail = "Amount must be a positive number."


class InvalidDateRangeException(AppException):
    status_code = 400
    detail = "Invalid date range. start_date must be on or before end_date."


class CategoryInUseException(AppException):
    status_code = 409
    detail = "Category is in use by transactions and cannot be deleted."


class EmailSendingException(AppException):
    status_code = 502
    detail = "Failed to send email. Check your SMTP configuration."


class InvalidBudgetException(AppException):
    status_code = 400
    detail = "Invalid budget. Budgets can only be set for EXPENSE categories."


class BudgetNotFoundException(AppException):
    status_code = 404
    detail = "Budget not found."


class BudgetAlreadyExistsException(AppException):
    status_code = 409
    detail = "A budget already exists for this category."
