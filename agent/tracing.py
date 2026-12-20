from dataclasses import dataclass, field
from typing import Any


@dataclass
class ToolTrace:

    tool_name: str
    arguments: dict[str, Any]
    iteration: int

    status: str = "requested"
    result: str | None = None
    is_error: bool | None = None
    error_type: str | None = None


@dataclass
class ExecutionTrace:

    user_input: str

    tool_calls: list[ToolTrace] = field(
        default_factory=list
    )

    iterations: int = 0
    final_response: str | None = None
    status: str = "running"
    error: str | None = None