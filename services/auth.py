from sqlalchemy import select

from database import SessionLocal
from models.user import User
from api.security import hash_password, verify_password


DUMMY_PASSWORD_HASH = hash_password("unused-dummy-password")


def authenticate_user(
    username: str,
    password: str
) -> User | None:

    username = username.strip().lower()

    with SessionLocal() as session:

        user = session.scalar(
            select(User).where(User.username == username)
        )

        password_hash = (
            user.password_hash if user else DUMMY_PASSWORD_HASH
        )

        valid_password = verify_password(
            password,
            password_hash
        )

        if not user or not valid_password or not user.is_active:
            return None

        return user


def get_active_user(user_id: int) -> User | None:

    with SessionLocal() as session:

        user = session.get(User, user_id)

        if not user or not user.is_active:
            return None

        return user