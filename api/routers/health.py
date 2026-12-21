from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from database import engine


router = APIRouter()


@router.get("/health")
def health_check():

    return {
        "status": "healthy",
        "service": "lunchy-ai-api"
    }


@router.get("/health/ready")
def readiness_check(request: Request):

    database_ready = False

    try:

        with engine.connect() as connection:

            result = connection.execute(
                text("SELECT 1")
            )

            database_ready = result.scalar() == 1

    except SQLAlchemyError:
        database_ready = False

    mcp_client = getattr(
        request.app.state,
        "mcp_client",
        None
    )

    mcp_ready = (
        mcp_client is not None
        and mcp_client.session is not None
        and bool(mcp_client.tools)
    )

    ready = database_ready and mcp_ready

    return JSONResponse(
        status_code=200 if ready else 503,
        content={
            "status": "ready" if ready else "not_ready",
            "database": (
                "connected"
                if database_ready
                else "unavailable"
            ),
            "mcp": (
                "initialized"
                if mcp_ready
                else "unavailable"
            )
        }
    )