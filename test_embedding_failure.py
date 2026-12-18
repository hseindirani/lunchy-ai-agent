from unittest.mock import patch

from agent.exceptions import EmbeddingError

from mcp_integration.server import (
    knowledge_search,
    check_ingredient_stock
)


with patch(
    "rag.retrieval.get_embedding_model",
    side_effect=EmbeddingError(
        "Simulated embedding model failure."
    )
):
    knowledge_result = knowledge_search(
        query="Milk supplier delivery schedule"
    )

    inventory_result = check_ingredient_stock(
        ingredient_name="Milk"
    )

    print("\nKnowledge result:")
    print(knowledge_result)

    print("\nInventory result:")
    print(inventory_result)

    assert knowledge_result["is_error"] is True
    assert knowledge_result["error_type"] == "embedding_error"
    assert inventory_result["is_error"] is False

    print("\nFailure isolation test passed.")