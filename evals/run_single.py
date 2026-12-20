import asyncio
import json

from pathlib import Path
from unittest.mock import patch

from agent.orchestrator import AgentOrchestrator
from mcp_integration.client import MCPClient
from evals.evaluators import evaluate_trajectory
from evals.judge import LLMJudge


DATASET_PATH = (
    Path(__file__).parent / "datasets" / "baseline.json"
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

    trajectory_results = evaluate_trajectory(
        test_case, trace
    )

    judge = LLMJudge()

    response_results = await asyncio.to_thread(
        judge.evaluate,
        test_case,
        trace
    )

    results = {
        "case_id": test_case["id"],
        "trajectory": trajectory_results,
        "response": response_results,
        "passed": (
            trajectory_results["passed"]
            and response_results["passed"]
        )
    }

    print("\nAgent response:")
    print(response)

    print("\nEvaluation results:")
    print(json.dumps(results, indent=4))


if __name__ == "__main__":
    asyncio.run(main())