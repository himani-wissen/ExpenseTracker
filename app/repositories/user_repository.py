from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.user import User


class UserRepository:

    def __init__(self, db: Session):
        self.db = db

    def get_by_email(self, email: str):
        """Look up user by email (case-insensitive)."""
        return (
            self.db.query(User)
            .filter(func.lower(User.email) == func.lower(email))
            .first()
        )

    def create(self, user: User):
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user
