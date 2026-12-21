from fastapi import Request, HTTPException, status

from mcp_integration.client import MCPClient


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