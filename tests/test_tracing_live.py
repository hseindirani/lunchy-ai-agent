import asyncio
import json

from dataclasses import asdict

from agent.orchestrator import AgentOrchestrator
from mcp_integration.client import MCPClient


async def main():

    mcp_client = MCPClient()

    async with mcp_client.connect():

        orchestrator = AgentOrchestrator(mcp_client)

        response = await orchestrator.run(
            "What was our total revenue between "
            "December 7 and December 13, 2026?"
        )

        print("\nAgent response:")
        print(response)

        trace = orchestrator.last_trace

        print("\nExecution trace:")
        print(
            json.dumps(
                asdict(trace),
                indent=4,
                ensure_ascii=False
            )
        )


if __name__ == "__main__":
    asyncio.run(main())