class AgentError(Exception):
    pass


class AgentAPIError(AgentError):
    pass


class EmbeddingError(AgentError):
    pass