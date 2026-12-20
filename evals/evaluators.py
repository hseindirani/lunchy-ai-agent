from agent.tracing import ExecutionTrace, ToolTrace


def matches_expected_tool(
    expected: dict,
    actual: ToolTrace
) -> bool:

    if actual.tool_name != expected["name"]:
        return False

    if actual.status != "executed":
        return False

    if "arguments" in expected:
        return actual.arguments == expected["arguments"]

    return True


def evaluate_tool_selection(
    test_case: dict,
    trace: ExecutionTrace
) -> bool:

    expected_tools = {
        tool["name"]
        for tool in test_case["expected_tools"]
    }

    actual_tools = {
        tool.tool_name
        for tool in trace.tool_calls
        if tool.status == "executed"
    }

    return expected_tools.issubset(actual_tools)


def evaluate_tool_arguments(
    test_case: dict,
    trace: ExecutionTrace
) -> bool:

    return all(
        any(
            matches_expected_tool(expected, actual)
            for actual in trace.tool_calls
        )
        for expected in test_case["expected_tools"]
    )


def evaluate_forbidden_tools(
    test_case: dict,
    trace: ExecutionTrace
) -> bool:

    forbidden_tools = set(
        test_case["forbidden_tools"]
    )

    return not any(
        tool.tool_name in forbidden_tools
        and tool.status != "blocked"
        for tool in trace.tool_calls
    )


def evaluate_tool_success(
    test_case: dict,
    trace: ExecutionTrace
) -> bool:

    return all(
        any(
            matches_expected_tool(expected, actual)
            and actual.is_error is False
            for actual in trace.tool_calls
        )
        for expected in test_case["expected_tools"]
    )


def evaluate_trajectory(
    test_case: dict,
    trace: ExecutionTrace
) -> dict:

    results = {
        "tool_selection": evaluate_tool_selection(
            test_case, trace
        ),
        "tool_arguments": evaluate_tool_arguments(
            test_case, trace
        ),
        "forbidden_tools": evaluate_forbidden_tools(
            test_case, trace
        ),
        "tool_success": evaluate_tool_success(
            test_case, trace
        ),
        "interaction_completed": (
            trace.status == "completed"
        )
    }

    results["passed"] = all(results.values())

    return results