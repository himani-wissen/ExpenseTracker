class UserAlreadyExistsException(Exception):
    """Raised when a user with the given email already exists."""
    pass


class InvalidCredentialsException(Exception):
    """Raised when login credentials are invalid."""
    pass