import asyncio
import json

from pathlib import Path
from unittest.mock import patch

from agent.orchestrator import AgentOrchestrator
from mcp_integration.client import MCPClient

from evals.evaluators import evaluate_trajectory
from evals.retrieval import (
    extract_retrieved_chunks,
    evaluate_expected_sources
)
from evals.retrieval_judge import RetrievalJudge
from evals.judge import LLMJudge


DATASET_PATH = (
    Path(__file__).parent / "datasets" / "rag.json"
)


async def main():

    with DATASET_PATH.open(encoding="utf-8") as file:
        dataset = json.load(file)

    test_case = dataset[0]

    print("\nEvaluation case:", test_case["id"])
    print("Question:", test_case["input"])

    mcp_client = MCPClient()

    async with mcp_client.connect():

        agent = AgentOrchestrator(mcp_client)

        with patch("builtins.input", return_value="no"):
            response = await agent.run(test_case["input"])

        trace = agent.last_trace

    # 1. Trajectory evaluation

    trajectory_results = evaluate_trajectory(
        test_case, trace
    )

    # 2. Retrieval evaluation

    chunks = extract_retrieved_chunks(trace)

    source_match = evaluate_expected_sources(
        test_case, chunks
    )

    retrieval_judge = RetrievalJudge()

    retrieval_results = await asyncio.to_thread(
        retrieval_judge.evaluate,
        test_case,
        chunks
    )

    # 3. Response evaluation

    response_judge = LLMJudge()

    response_results = await asyncio.to_thread(
        response_judge.evaluate,
        test_case,
        trace
    )

    # 4. Combine evaluation results

    results = {
        "case_id": test_case["id"],
        "trajectory": trajectory_results,
        "retrieval": {
            "expected_sources_retrieved": source_match,
            **retrieval_results
        },
        "response": response_results
    }

    print("\nAgent response:")
    print(response)

    print("\nRetrieved chunks:")
    print(json.dumps(chunks, indent=4))

    print("\nEvaluation results:")
    print(json.dumps(results, indent=4))


if __name__ == "__main__":
    asyncio.run(main())