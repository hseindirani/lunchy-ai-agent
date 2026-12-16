import json
from decimal import Decimal
from datetime import datetime, date


def serialize_value(value):

    if isinstance(value, Decimal):
        return str(value)

    if isinstance(value, (datetime, date)):
        return value.isoformat()

    raise TypeError(
        f"Unsupported type: {type(value).__name__}"
    )


def serialize_tool_result(result) -> str:

    return json.dumps(
        result,
        default=serialize_value,
        ensure_ascii=False
    )