from uuid import UUID

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.dependencies import get_db
from app.models.user import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid authentication credentials.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM],
            options={"verify_aud": settings.JWT_AUDIENCE is not None},
            audience=settings.JWT_AUDIENCE,
            issuer=settings.JWT_ISSUER,
        )

        user_uuid = payload.get("sub")

        if user_uuid is None:
            raise credentials_exception

    except JWTError:
        raise credentials_exception

    try:
        user_uuid_parsed = UUID(user_uuid)
    except (ValueError, AttributeError):
        raise credentials_exception

    user = (
        db.query(User)
        .filter(User.uuid == user_uuid_parsed)
        .first()
    )

    if user is None:
        raise credentials_exception

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive.",
        )

    return user
