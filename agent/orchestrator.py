import os
import json
import asyncio

from dotenv import load_dotenv

from agent.client import ClaudeClient
from agent.prompts import build_system_prompt
from agent.exceptions import AgentError
from mcp_integration.client import MCPClient

load_dotenv()


class AgentOrchestrator:

    def __init__(self, mcp_client: MCPClient):

        self.client = ClaudeClient()
        self.mcp_client = mcp_client

        self.max_iterations = int(
            os.getenv("AGENT_MAX_ITERATIONS", "5")
        )

        self.max_input_length = int(
            os.getenv("AGENT_MAX_INPUT_LENGTH", "2000")
        )

        self.max_history_turns = int(
            os.getenv("AGENT_MAX_HISTORY_TURNS", "10")
        )

        self.max_tool_calls = int(
            os.getenv("AGENT_MAX_TOOL_CALLS", "10")
        )

        limits = [
            self.max_iterations,
            self.max_input_length,
            self.max_history_turns,
            self.max_tool_calls
        ]

        if any(limit <= 0 for limit in limits):
            raise AgentError("Agent limits must be positive.")

        self.messages = []

    def reset_conversation(self):
        self.messages.clear()

    def validate_input(self, user_input: str) -> str:

        user_input = user_input.strip()

        if not user_input:
            raise AgentError("Please enter a question.")

        if len(user_input) > self.max_input_length:
            raise AgentError(
                f"Your message exceeds the maximum length "
                f"of {self.max_input_length} characters."
            )

        return user_input

    def trim_history(self):

        turn_starts = [
            index
            for index, message in enumerate(self.messages)
            if message["role"] == "user"
            and isinstance(message["content"], str)
        ]

        if len(turn_starts) > self.max_history_turns:
            start_index = turn_starts[-self.max_history_turns]
            self.messages = self.messages[start_index:]

    async def run(self, user_input: str) -> str:

        user_input = self.validate_input(user_input)

        messages = self.messages.copy()

        messages.append({
            "role": "user",
            "content": user_input
        })

        system_prompt = build_system_prompt()

        tool_call_count = 0
        executed_tools = set()
        database_failed = False

        for iteration in range(self.max_iterations):

            response = await asyncio.to_thread(
                self.client.send_message,
                messages=messages,
                system_prompt=system_prompt,
                tools=self.mcp_client.tools
            )

            if response.stop_reason == "end_turn":

                messages.append({
                    "role": "assistant",
                    "content": response.content
                })

                self.messages = messages
                self.trim_history()

                return "\n".join(
                    block.text
                    for block in response.content
                    if block.type == "text"
                )

            if response.stop_reason == "max_tokens":
                raise AgentError(
                    "Response exceeded the configured output token limit."
                )

            if response.stop_reason != "tool_use":
                raise AgentError(
                    f"Unexpected stop reason: {response.stop_reason}"
                )

            messages.append({
                "role": "assistant",
                "content": response.content
            })

            tool_results = []

            for block in response.content:

                if block.type != "tool_use":
                    continue

                tool_call_count += 1

                if tool_call_count > self.max_tool_calls:
                    raise AgentError(
                        "Maximum tool call limit reached."
                    )

                tool_signature = (
                    block.name,
                    json.dumps(block.input, sort_keys=True)
                )

                if database_failed:

                    result = {
                        "content": (
                            "Database access has failed during this "
                            "request. Further database calls are blocked."
                        ),
                        "is_error": True
                    }

                elif tool_signature in executed_tools:

                    result = {
                        "content": (
                            "This tool has already been called with "
                            "the same parameters during this request. "
                            "Use the previous result."
                        ),
                        "is_error": True
                    }

                else:

                    executed_tools.add(tool_signature)

                    result = await self.execute_tool(
                        block.name,
                        block.input
                    )

                    if result.get("error_type") == "database_error":
                        database_failed = True

                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": result["content"],
                    "is_error": result["is_error"]
                })

            messages.append({
                "role": "user",
                "content": tool_results
            })

        raise AgentError("Maximum iterations reached.")

    async def execute_tool(
        self,
        tool_name: str,
        tool_input: dict
    ) -> dict:

        print("Executing MCP tool:", tool_name, tool_input)

        return await self.mcp_client.execute_tool(
            tool_name,
            tool_input
        )