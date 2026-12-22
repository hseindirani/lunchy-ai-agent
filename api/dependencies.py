import os
import jwt

from fastapi import Depends, HTTPException, Request, status

from mcp_integration.client import MCPClient
from api.security import AUTH_COOKIE_NAME, decode_access_token
from services.auth import get_active_user
from models.user import User


APP_ORIGIN = os.environ["APP_ORIGIN"]


def get_mcp_client(request: Request) -> MCPClient:

    mcp_client = getattr(
        request.app.state,
        "mcp_client",
        None
    )

    if mcp_client is None or mcp_client.session is None:

        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="MCP service is unavailable."
        )

    return mcp_client


def get_current_user(request: Request) -> User:

    token = request.cookies.get(AUTH_COOKIE_NAME)

    if not token:
        raise HTTPException(
            status_code=401,
            detail="Authentication required."
        )

    try:
        user_id = decode_access_token(token)

    except (jwt.InvalidTokenError, ValueError, TypeError):
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired session."
        )

    user = get_active_user(user_id)

    if not user:
        raise HTTPException(
            status_code=401,
            detail="Account unavailable."
        )

    return user


def require_roles(*allowed_roles: str):

    def check_role(
        user: User = Depends(get_current_user)
    ) -> User:

        if user.role not in allowed_roles:
            raise HTTPException(
                status_code=403,
                detail="Insufficient permissions."
            )

        return user

    return check_role


def verify_request_origin(request: Request) -> None:

    if request.method in {"GET", "HEAD", "OPTIONS"}:
        return

    origin = request.headers.get("origin")

    if origin != APP_ORIGIN:
        raise HTTPException(
            status_code=403,
            detail="Invalid request origin."
        )