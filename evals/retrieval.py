import json

from agent.tracing import ExecutionTrace
from agent.exceptions import AgentError


def extract_retrieved_chunks(
    trace: ExecutionTrace
) -> list[dict]:

    chunks = []
    seen_chunks = set()

    for tool in trace.tool_calls:

        if tool.tool_name != "knowledge_search":
            continue

        if tool.status != "executed":
            continue

        if tool.is_error is not False:
            continue

        try:
            results = json.loads(tool.result)

        except (json.JSONDecodeError, TypeError) as error:
            raise AgentError(
                "Invalid knowledge search result."
            ) from error

        if not isinstance(results, list):
            raise AgentError(
                "Knowledge search result must be a list."
            )

        for chunk in results:

            required_fields = {
                "title",
                "source",
                "chunk_index",
                "content",
                "similarity"
            }

            if (
                not isinstance(chunk, dict)
                or not required_fields.issubset(chunk)
            ):
                raise AgentError(
                    "Invalid retrieved chunk structure."
                )

            chunk_key = (
                chunk["source"],
                chunk["chunk_index"]
            )

            if chunk_key not in seen_chunks:
                chunks.append(chunk)
                seen_chunks.add(chunk_key)

    return chunks


def evaluate_expected_sources(
    test_case: dict,
    chunks: list[dict]
) -> bool:

    expected_sources = set(
        test_case["expected_sources"]
    )

    actual_sources = {
        chunk["source"]
        for chunk in chunks
    }

    return expected_sources.issubset(actual_sources)