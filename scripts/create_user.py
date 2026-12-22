from getpass import getpass

from sqlalchemy import select

from database import SessionLocal
from models.user import User
from api.security import hash_password


def main():
    username = input("Username: ").strip().lower()
    role = input("Role (manager/owner): ").strip().lower()

    if not username or len(username) > 100:
        print("Invalid username.")
        return

    if role not in {"manager", "owner"}:
        print("Invalid role.")
        return

    password = getpass("Password: ")
    confirmation = getpass("Confirm password: ")

    if len(password) < 4:
        print("Password must contain at least 4 characters.")
        return

    if password != confirmation:
        print("Passwords do not match.")
        return

    with SessionLocal.begin() as session:

        existing_user = session.scalar(
            select(User).where(User.username == username)
        )

        if existing_user:
            print("Username already exists.")
            return

        user = User(
            username=username,
            password_hash=hash_password(password),
            role=role,
            is_active=True
        )

        session.add(user)

    print(f"User '{username}' created successfully.")


if __name__ == "__main__":
    main()