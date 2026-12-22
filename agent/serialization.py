import json

from datetime import date, datetime
from decimal import Decimal
from uuid import UUID


def serialize_value(value):

    if isinstance(value, Decimal):
        return str(value)

    if isinstance(value, (date, datetime)):
        return value.isoformat()

    if isinstance(value, UUID):
        return str(value)

    raise TypeError(
        f"Unsupported type: {type(value).__name__}"
    )


def serialize_tool_result(result) -> str:

    return json.dumps(
        result,
        default=serialize_value,
        ensure_ascii=False
    )