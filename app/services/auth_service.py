from sqlalchemy.orm import Session

from app.core.security import (
    create_access_token,
    hash_password,
    verify_password,
)
from app.exceptions.auth import (
    InvalidCredentialsException,
    UserAlreadyExistsException,
)
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserCreate


class AuthService:

    def __init__(self, db: Session):
        self.user_repository = UserRepository(db)

    def register(self, user_data: UserCreate):

        existing_user = self.user_repository.get_by_email(user_data.email)

        if existing_user:
            raise UserAlreadyExistsException(
                "Email is already registered."
            )

        user = User(
            full_name=user_data.full_name,
            email=user_data.email,
            password_hash=hash_password(user_data.password),
        )

        return self.user_repository.create(user)

    def login(self, email: str, password: str):

        user = self.user_repository.get_by_email(email)

        if not user:
            raise InvalidCredentialsException(
                "Invalid email or password."
            )

        if not verify_password(password, user.password_hash):
            raise InvalidCredentialsException(
                "Invalid email or password."
            )

        token = create_access_token(str(user.uuid))

        return {
            "access_token": token,
            "token_type": "bearer",
        }