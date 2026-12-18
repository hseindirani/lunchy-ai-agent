from unittest.mock import patch

from agent.orchestrator import AgentOrchestrator
from agent.exceptions import EmbeddingError


agent = AgentOrchestrator()

with patch(
    "rag.retrieval.get_embedding_model",
    side_effect=EmbeddingError(
        "Simulated embedding model failure."
    )
):
    knowledge_result = agent.execute_tool(
        "search_knowledge",
        {"query": "Milk supplier delivery schedule"}
    )

    inventory_result = agent.execute_tool(
        "get_ingredient_stock",
        {"ingredient_name": "Milk"}
    )

    print("\nKnowledge result:")
    print(knowledge_result)

    print("\nInventory result:")
    print(inventory_result)

    assert knowledge_result["is_error"] is True
    assert knowledge_result["error_type"] == "embedding_error"
    assert inventory_result["is_error"] is False

    print("\nFailure isolation test passed.")