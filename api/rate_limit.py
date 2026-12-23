from collections import deque
from threading import Lock
from time import monotonic

from fastapi import HTTPException


MAX_ATTEMPTS = 5
WINDOW_SECONDS = 15 * 60
MAX_TRACKED_USERS = 10000

_attempts: dict[str, deque[float]] = {}
_lock = Lock()


def check_login_rate_limit(username: str) -> None:

    username = username.strip().lower()
    now = monotonic()

    with _lock:

        expired_users = []

        for key, attempts in _attempts.items():

            while attempts and now - attempts[0] >= WINDOW_SECONDS:
                attempts.popleft()

            if not attempts:
                expired_users.append(key)

        for key in expired_users:
            del _attempts[key]

        if username not in _attempts:

            if len(_attempts) >= MAX_TRACKED_USERS:
                raise HTTPException(
                    status_code=429,
                    detail="Too many login requests. Try again later."
                )

            _attempts[username] = deque()

        attempts = _attempts[username]

        if len(attempts) >= MAX_ATTEMPTS:

            retry_after = max(
                1,
                int(WINDOW_SECONDS - (now - attempts[0])) + 1
            )

            raise HTTPException(
                status_code=429,
                detail="Too many login attempts. Try again later.",
                headers={"Retry-After": str(retry_after)}
            )

        attempts.append(now)


def clear_login_attempts(username: str) -> None:

    username = username.strip().lower()

    with _lock:
        _attempts.pop(username, None)