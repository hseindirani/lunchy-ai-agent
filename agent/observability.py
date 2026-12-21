from dotenv import load_dotenv
from langfuse import Langfuse

load_dotenv()


def should_export_span(span) -> bool:

    scope = span.instrumentation_scope

    if scope and scope.name == "com.anthropic.sdk.python":
        return False

    return True


langfuse = Langfuse(
    should_export_span=should_export_span
)