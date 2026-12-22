import os
import json
import asyncio

from copy import deepcopy
from collections.abc import Callable, Awaitable

from dotenv import load_dotenv
from langfuse import observe, get_client

from agent.client import ClaudeClient
from agent.prompts import build_system_prompt
from agent.exceptions import AgentError
from agent.permissions import authorize_tool, WRITE_TOOLS
from agent.tracing import ExecutionTrace, ToolTrace
from mcp_integration.client import MCPClient
from agent.write_tools import WRITE_TOOL_SCHEMAS

load_dotenv()


class AgentOrchestrator:

    def __init__(
        self,
        mcp_client: MCPClient,
        tool_authorizer: Callable[
            [str, dict],
            Awaitable[dict | None]
        ] = authorize_tool,
        additional_tools: list[dict] | None = None
    ):

        self.client = ClaudeClient()
        self.mcp_client = mcp_client
        self.tool_authorizer = tool_authorizer
        self.additional_tools = additional_tools or []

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
        self.system_prompt = build_system_prompt()

        self.last_trace: ExecutionTrace | None = None

    def reset_conversation(self):

        self.messages.clear()
        self.system_prompt = build_system_prompt()
        self.last_trace = None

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

            start_index = turn_starts[
                -self.max_history_turns
            ]

            self.messages = self.messages[start_index:]

    @observe(
        name="lunchy-agent-interaction",
        as_type="agent",
        capture_input=False,
        capture_output=False
    )
    async def run(self, user_input: str) -> str:

        langfuse = get_client()

        self.last_trace = ExecutionTrace(
            user_input=user_input
        )

        try:

            user_input = self.validate_input(user_input)

            self.last_trace.user_input = user_input

            final_response = await self._run(user_input)

            self.last_trace.final_response = final_response
            self.last_trace.status = "completed"

            return final_response

        except AgentError as error:

            self.last_trace.status = "failed"
            self.last_trace.error = str(error)

            raise

        except Exception as error:

            self.last_trace.status = "failed"
            self.last_trace.error = type(error).__name__

            raise

        finally:

            langfuse.update_current_span(
                metadata={
                    "iterations": self.last_trace.iterations,
                    "tool_calls": len(self.last_trace.tool_calls),
                    "blocked_tool_calls": sum(
                        tool.status == "blocked"
                        for tool in self.last_trace.tool_calls
                    )
                },
                output={
                    "status": self.last_trace.status
                }
            )

    async def _run(self, user_input: str) -> str:

        messages = self.messages.copy()

        messages.append({
            "role": "user",
            "content": user_input
        })

        tool_call_count = 0
        executed_tools = set()
        database_failed = False
        write_declined = False

        for iteration in range(self.max_iterations):

            self.last_trace.iterations = iteration + 1

            response = await asyncio.to_thread(
                self.client.send_message,
                messages=messages,
                system_prompt=self.system_prompt,
                tools=[
                    *self.mcp_client.tools,
                    *WRITE_TOOL_SCHEMAS,
                    *self.additional_tools
                ]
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
                    "Response exceeded the configured "
                    "output token limit."
                )

            if response.stop_reason != "tool_use":

                raise AgentError(
                    f"Unexpected stop reason: "
                    f"{response.stop_reason}"
                )

            messages.append({
                "role": "assistant",
                "content": response.content
            })

            tool_results = []

            for block in response.content:

                if block.type != "tool_use":
                    continue

                tool_trace = ToolTrace(
                    tool_name=block.name,
                    arguments=deepcopy(block.input),
                    iteration=iteration + 1
                )

                self.last_trace.tool_calls.append(
                    tool_trace
                )

                tool_call_count += 1

                if tool_call_count > self.max_tool_calls:

                    tool_trace.status = "blocked"
                    tool_trace.is_error = True
                    tool_trace.error_type = "tool_call_limit"

                    raise AgentError(
                        "Maximum tool call limit reached."
                    )

                tool_signature = (
                    block.name,
                    json.dumps(block.input, sort_keys=True)
                )

                if database_failed:

                    tool_trace.status = "blocked"

                    result = {
                        "content": (
                            "Database access has failed during this "
                            "request. Further database calls are blocked."
                        ),
                        "is_error": True,
                        "error_type": "database_blocked"
                    }

                elif write_declined and block.name in WRITE_TOOLS:

                    tool_trace.status = "blocked"

                    result = {
                        "content": (
                            "The user declined a write operation. "
                            "Further write operations are blocked "
                            "during this request."
                        ),
                        "is_error": True,
                        "error_type": "user_declined"
                    }

                elif tool_signature in executed_tools:

                    tool_trace.status = "blocked"

                    result = {
                        "content": (
                            "This tool has already been called with "
                            "the same parameters during this request. "
                            "Use the previous result."
                        ),
                        "is_error": True,
                        "error_type": "duplicate_tool_call"
                    }

                else:

                    executed_tools.add(tool_signature)

                    result = await self.execute_tool(
                        block.name,
                        block.input
                    )

                    if result.get("error_type") in {
                        "permission_denied",
                        "user_declined",
                        "confirmation_required"
                    }:

                        tool_trace.status = "blocked"

                    else:

                        tool_trace.status = "executed"

                    if result.get("error_type") == "database_error":
                        database_failed = True

                    if result.get("error_type") == "user_declined":
                        write_declined = True

                tool_trace.result = result["content"]
                tool_trace.is_error = result["is_error"]
                tool_trace.error_type = result.get("error_type")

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

    @observe(
        name="mcp-tool-execution",
        as_type="tool",
        capture_input=False,
        capture_output=False
    )
    async def execute_tool(
        self,
        tool_name: str,
        tool_input: dict
    ) -> dict:

        langfuse = get_client()

        langfuse.update_current_span(
            name=tool_name,
            metadata={
                "tool_name": tool_name,
                "operation": (
                    "write"
                    if tool_name in WRITE_TOOLS
                    else "read_or_unknown"
                )
            }
        )

        local_result = await self.tool_authorizer(
            tool_name,
            tool_input
        )

        if local_result is not None:

            error_type = local_result.get("error_type")

            langfuse.update_current_span(
                level=(
                    "WARNING"
                    if local_result["is_error"]
                    else "DEFAULT"
                ),
                status_message=error_type,
                output={
                    "status": (
                        "handled_with_error"
                        if local_result["is_error"]
                        else "completed"
                    ),
                    "is_error": local_result["is_error"],
                    "error_type": error_type
                }
            )

            return local_result

        print("Executing MCP tool:", tool_name, tool_input)

        result = await self.mcp_client.execute_tool(
            tool_name,
            tool_input
        )

        langfuse.update_current_span(
            level="ERROR" if result["is_error"] else "DEFAULT",
            status_message=result.get("error_type"),
            output={
                "is_error": result["is_error"],
                "error_type": result.get("error_type")
            }
        )

        return result