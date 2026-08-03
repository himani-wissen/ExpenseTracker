class CategoryAlreadyExistsException(Exception):
    """Raised when a category with the same name already exists."""
    pass


class CategoryNotFoundException(Exception):
    """Raised when a category does not exist."""
    pass