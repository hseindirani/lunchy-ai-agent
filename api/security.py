import os
from datetime import datetime, timedelta, timezone

import jwt
from dotenv import load_dotenv
from pwdlib import PasswordHash

load_dotenv()

JWT_SECRET_KEY = os.environ["JWT_SECRET_KEY"]
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
JWT_EXPIRATION_MINUTES = int(
    os.getenv("JWT_EXPIRATION_MINUTES", "480")
)

AUTH_COOKIE_NAME = "lunchy_access_token"
AUTH_COOKIE_SECURE = (
    os.getenv("AUTH_COOKIE_SECURE", "true").lower() == "true"
)

if len(JWT_SECRET_KEY) < 32:
    raise RuntimeError("JWT secret key is too short.")

if JWT_ALGORITHM != "HS256":
    raise RuntimeError("Unsupported JWT algorithm.")

if JWT_EXPIRATION_MINUTES <= 0:
    raise RuntimeError("Invalid JWT expiration.")

password_hasher = PasswordHash.recommended()


def hash_password(password: str) -> str:
    return password_hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    return password_hasher.verify(password, password_hash)


def create_access_token(user_id: int) -> str:
    now = datetime.now(timezone.utc)

    payload = {
        "sub": str(user_id),
        "iat": now,
        "exp": now + timedelta(minutes=JWT_EXPIRATION_MINUTES),
        "iss": "lunchy-api",
        "aud": "lunchy-web"
    }

    return jwt.encode(
        payload,
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM
    )


def decode_access_token(token: str) -> int:
    payload = jwt.decode(
        token,
        JWT_SECRET_KEY,
        algorithms=[JWT_ALGORITHM],
        issuer="lunchy-api",
        audience="lunchy-web",
        options={
            "require": ["sub", "iat", "exp", "iss", "aud"]
        }
    )

    return int(payload["sub"])