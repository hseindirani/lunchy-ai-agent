import os
import sys
import json

from contextlib import asynccontextmanager

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from agent.exceptions import AgentError


class MCPClient:

    def __init__(self):
        self.session = None
        self.tools = []
        self.tool_names = set()

    @asynccontextmanager
    async def connect(self):

        database_env = {
            key: os.environ[key]
            for key in [
                "DB_HOST",
                "DB_PORT",
                "DB_NAME",
                "DB_USER",
                "DB_PASSWORD",
                "DB_SSLMODE",
                "PGSSLROOTCERT",
                "HF_HOME"
            ]
            if key in os.environ
        }

        server_params = StdioServerParameters(
            command=sys.executable,
            args=["-m", "mcp_integration.server"],
            env=database_env
        )

        with open("mcp_server.log", "a", encoding="utf-8") as log:

            async with stdio_client(
                server_params,
                errlog=log
            ) as (read, write):

                async with ClientSession(read, write) as session:

                    await session.initialize()

                    self.session = session

                    try:
                        await self.discover_tools()
                        yield self

                    finally:
                        self.session = None
                        self.tools = []
                        self.tool_names.clear()

    async def discover_tools(self):

        if self.session is None:
            raise AgentError("MCP server is not connected.")

        result = await self.session.list_tools()

        self.tools = [
            {
                "name": tool.name,
                "description": tool.description or "",
                "input_schema": tool.input_schema
            }
            for tool in result.tools
        ]

        self.tool_names = {
            tool["name"] for tool in self.tools
        }

        return self.tools

    async def execute_tool(
        self,
        tool_name: str,
        arguments: dict
    ) -> dict:

        if self.session is None:
            raise AgentError("MCP server is not connected.")

        if tool_name not in self.tool_names:
            return {
                "content": f"Unknown tool: {tool_name}",
                "is_error": True
            }

        try:
            result = await self.session.call_tool(
                tool_name,
                arguments=arguments
            )

        except Exception as error:
            raise AgentError(
                "Communication with the MCP server failed."
            ) from error

        content = "\n".join(
            block.text
            for block in result.content
            if block.type == "text"
        )

        if result.is_error:
            return {
                "content": content or "MCP tool execution failed.",
                "is_error": True
            }

        try:
            payload = json.loads(content)

            if (
                isinstance(payload, dict)
                and isinstance(payload.get("is_error"), bool)
                and isinstance(payload.get("content"), str)
            ):
                return payload

        except json.JSONDecodeError:
            pass

        return {
            "content": content,
            "is_error": False
        }