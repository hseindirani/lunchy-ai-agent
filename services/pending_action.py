import logging

from datetime import datetime, timedelta, timezone
from uuid import UUID

from sqlalchemy import select
from fastapi.encoders import jsonable_encoder

from database import SessionLocal
from models.pending_action import PendingAction
from models.conversation import Conversation
from models.user import User

from agent.permissions import WRITE_TOOLS
from agent.write_tools import execute_write_tool


logger = logging.getLogger(__name__)

ACTION_EXPIRATION_MINUTES = 15


def serialize_action(action: PendingAction) -> dict:

    return {
        "id": action.id,
        "conversation_id": action.conversation_id,
        "user_id": action.user_id,
        "tool_name": action.tool_name,
        "arguments": action.arguments,
        "status": action.status,
        "result": action.result,
        "created_at": action.created_at,
        "expires_at": action.expires_at,
        "resolved_at": action.resolved_at
    }


def validate_arguments(
    tool_name: str,
    arguments: dict
) -> None:

    if tool_name not in WRITE_TOOLS:
        raise ValueError("Unsupported write operation.")

    if tool_name == "create_purchase_order_drafts":

        if set(arguments) != {"start_date", "end_date"}:
            raise ValueError("Invalid purchasing arguments.")

        from datetime import date

        for value in arguments.values():
            if not isinstance(value, str):
                raise ValueError("Invalid date.")

        start = date.fromisoformat(arguments["start_date"])
        end = date.fromisoformat(arguments["end_date"])

        if start > end:
            raise ValueError("Invalid date range.")

    elif tool_name == "request_purchase_order_approval":

        if set(arguments) != {"order_id"}:
            raise ValueError("Invalid approval arguments.")

        order_id = arguments["order_id"]

        if type(order_id) is not int or order_id <= 0:
            raise ValueError("Invalid purchase order ID.")


def create_pending_action(
    conversation_id: UUID,
    user_id: int,
    tool_name: str,
    arguments: dict
) -> dict:

    validate_arguments(tool_name, arguments)

    with SessionLocal.begin() as session:

        user = session.get(User, user_id)

        if not user or not user.is_active or user.role != "owner":
            raise PermissionError("Insufficient permissions.")

        conversation = session.scalar(
            select(Conversation)
            .where(Conversation.id == conversation_id)
            .with_for_update()
        )

        if conversation is None:
            raise LookupError("Conversation not found.")

        now = datetime.now(timezone.utc)

        existing_actions = session.scalars(
            select(PendingAction)
            .where(
                PendingAction.conversation_id == conversation_id,
                PendingAction.status.in_(["pending", "executing"])
            )
            .with_for_update()
        ).all()

        for action in existing_actions:

            if (
                action.status == "pending"
                and action.expires_at <= now
            ):
                action.status = "expired"
                action.resolved_at = now

            else:
                raise ValueError(
                    "Resolve the existing pending action first."
                )

        action = PendingAction(
            conversation_id=conversation_id,
            user_id=user_id,
            tool_name=tool_name,
            arguments=arguments,
            status="pending",
            expires_at=now + timedelta(
                minutes=ACTION_EXPIRATION_MINUTES
            )
        )

        session.add(action)
        session.flush()

        return serialize_action(action)


def list_pending_actions(
    conversation_id: UUID,
    user_id: int
) -> list[dict]:

    with SessionLocal.begin() as session:

        actions = session.scalars(
            select(PendingAction)
            .where(
                PendingAction.conversation_id == conversation_id,
                PendingAction.user_id == user_id
            )
            .order_by(PendingAction.created_at.desc())
            .with_for_update()
        ).all()

        now = datetime.now(timezone.utc)

        for action in actions:

            if (
                action.status == "pending"
                and action.expires_at <= now
            ):
                action.status = "expired"
                action.resolved_at = now

        return [
            serialize_action(action)
            for action in actions
        ]


def resolve_pending_action(
    action_id: UUID,
    conversation_id: UUID,
    user_id: int,
    confirmed: bool
) -> dict:

    with SessionLocal.begin() as session:

        user = session.get(User, user_id)

        if not user or not user.is_active or user.role != "owner":
            raise PermissionError("Insufficient permissions.")

        action = session.scalar(
            select(PendingAction)
            .where(
                PendingAction.id == action_id,
                PendingAction.conversation_id == conversation_id,
                PendingAction.user_id == user_id
            )
            .with_for_update()
        )

        if action is None:
            raise LookupError("Pending action not found.")

        if action.status != "pending":
            raise ValueError("Action has already been resolved or claimed.")

        now = datetime.now(timezone.utc)

        if action.expires_at <= now:

            action.status = "expired"
            action.resolved_at = now

            return serialize_action(action)

        if not confirmed:

            action.status = "declined"
            action.resolved_at = now

            return serialize_action(action)

        validate_arguments(
            action.tool_name,
            action.arguments
        )

        action.status = "executing"

        tool_name = action.tool_name
        arguments = dict(action.arguments)

    # The executing status is committed before running
    # the business operation.

    try:

        result = execute_write_tool(
            tool_name,
            arguments
        )

        final_status = "completed"

    except ValueError as error:

        result = {
            "content": str(error),
            "is_error": True,
            "error_type": "validation_error"
        }

        final_status = "failed"

    except Exception:

        logger.exception("Pending action execution failed.")

        result = {
            "content": (
                "Execution encountered an unexpected error. "
                "Verify the business data before retrying."
            ),
            "is_error": True,
            "error_type": "execution_error"
        }

        final_status = "failed"

    with SessionLocal.begin() as session:

        action = session.scalar(
            select(PendingAction)
            .where(PendingAction.id == action_id)
            .with_for_update()
        )

        if action is None:
            raise LookupError("Pending action not found.")

        action.status = final_status
        action.result = jsonable_encoder(result)
        action.resolved_at = datetime.now(timezone.utc)

        return serialize_action(action)