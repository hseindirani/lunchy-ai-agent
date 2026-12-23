import logging

from contextlib import asynccontextmanager

from fastapi import FastAPI


from api.routers import health, conversations
from mcp_integration.client import MCPClient
from api.routers import auth
from api.routers.purchase_orders import (
    router as purchase_orders_router
)
from api.routers.dashboard import router as dashboard_router

logger = logging.getLogger("uvicorn.error")


@asynccontextmanager
async def lifespan(app: FastAPI):

    mcp_client = MCPClient()

    async with mcp_client.connect():

        app.state.mcp_client = mcp_client

        logger.info(
            "Connected to MCP: %s tools discovered.",
            len(mcp_client.tools)
        )

        try:
            yield

        finally:
            app.state.mcp_client = None
            logger.info("Closing MCP connection.")


app = FastAPI(
    title="Lunchy AI API",
    description="AI-powered business operations platform.",
    version="0.1.0",
    lifespan=lifespan
)

app.include_router(
    health.router,
    prefix="/api",
    tags=["Health"]
)
app.include_router(
    conversations.router,
    prefix="/api",
    tags=["Conversations"]
)
app.include_router(
    auth.router,
    prefix="/api",
    tags=["Authentication"]
)
app.include_router(
    purchase_orders_router,
    prefix="/api",
    tags=["Purchase Orders"]
)
app.include_router(
    dashboard_router,
    prefix="/api",
    tags=["Dashboard"]
)