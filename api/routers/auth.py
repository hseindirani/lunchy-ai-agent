from fastapi import APIRouter, Depends, HTTPException, Response

from api.dependencies import (
    get_current_user,
    verify_request_origin
)
from api.rate_limit import (
    check_login_rate_limit,
    clear_login_attempts
)
from api.schemas.auth import LoginRequest, UserResponse
from api.security import (
    AUTH_COOKIE_NAME,
    AUTH_COOKIE_SECURE,
    JWT_EXPIRATION_MINUTES,
    create_access_token
)
from models.user import User
from services.auth import authenticate_user


router = APIRouter(
    prefix="/auth",
    dependencies=[Depends(verify_request_origin)]
)


@router.post("/login", response_model=UserResponse)
def login(
    request: LoginRequest,
    response: Response
):

    check_login_rate_limit(request.username)

    user = authenticate_user(
        request.username,
        request.password
    )

    if not user:
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password."
        )

    clear_login_attempts(request.username)

    token = create_access_token(user.id)

    response.set_cookie(
        key=AUTH_COOKIE_NAME,
        value=token,
        httponly=True,
        secure=AUTH_COOKIE_SECURE,
        samesite="strict",
        max_age=JWT_EXPIRATION_MINUTES * 60,
        path="/"
    )

    response.headers["Cache-Control"] = "no-store"

    return user


@router.get("/me", response_model=UserResponse)
def get_me(
    response: Response,
    user: User = Depends(get_current_user)
):

    response.headers["Cache-Control"] = "no-store"

    return user


@router.post("/logout", status_code=204)
def logout(response: Response):

    response.delete_cookie(
        key=AUTH_COOKIE_NAME,
        path="/",
        httponly=True,
        secure=AUTH_COOKIE_SECURE,
        samesite="strict"
    )

    response.headers["Cache-Control"] = "no-store"