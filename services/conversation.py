from uuid import UUID

from sqlalchemy import select
from fastapi.encoders import jsonable_encoder

from database import SessionLocal

from models.conversation import Conversation
from models.message import Message
from models.pending_action import PendingAction

from agent.orchestrator import AgentOrchestrator
from agent.prompts import build_system_prompt
from agent.permissions import build_web_authorizer
from agent.application_tools import APPLICATION_TOOL_SCHEMAS
from mcp_integration.client import MCPClient


def serialize_conversation(conversation: Conversation) -> dict:

    return {
        "id": conversation.id,
        "title": conversation.title,
        "created_at": conversation.created_at,
        "updated_at": conversation.updated_at
    }


def serialize_message(message: Message) -> dict:

    return {
        "id": message.id,
        "role": message.role,
        "content": message.content,
        "created_at": message.created_at
    }


def create_conversation() -> dict:

    with SessionLocal.begin() as session:

        conversation = Conversation(
            title="New conversation",
            system_prompt=build_system_prompt(),
            agent_history=[]
        )

        session.add(conversation)
        session.flush()

        return serialize_conversation(conversation)


def list_conversations() -> list[dict]:

    with SessionLocal() as session:

        conversations = session.scalars(
            select(Conversation)
            .order_by(Conversation.updated_at.desc())
        ).all()

        return [
            serialize_conversation(conversation)
            for conversation in conversations
        ]


def get_conversation(conversation_id: UUID) -> dict:

    with SessionLocal() as session:

        conversation = session.get(
            Conversation,
            conversation_id
        )

        if conversation is None:
            raise LookupError("Conversation not found.")

        messages = session.scalars(
            select(Message)
            .where(
                Message.conversation_id == conversation_id
            )
            .order_by(Message.id)
        ).all()

        return {
            **serialize_conversation(conversation),
            "messages": [
                serialize_message(message)
                for message in messages
            ]
        }


def delete_conversation(conversation_id: UUID) -> None:

    with SessionLocal.begin() as session:

        conversation = session.scalar(
            select(Conversation)
            .where(Conversation.id == conversation_id)
            .with_for_update()
        )

        if conversation is None:
            raise LookupError("Conversation not found.")

        executing_action = session.scalar(
            select(PendingAction.id)
            .where(
                PendingAction.conversation_id == conversation_id,
                PendingAction.status == "executing"
            )
            .limit(1)
        )

        if executing_action is not None:

            raise ValueError(
                "Cannot delete a conversation while "
                "an action is executing."
            )

        session.delete(conversation)


def load_agent_state(conversation_id: UUID) -> dict:

    with SessionLocal() as session:

        conversation = session.get(
            Conversation,
            conversation_id
        )

        if conversation is None:
            raise LookupError("Conversation not found.")

        return {
            "system_prompt": conversation.system_prompt,
            "agent_history": conversation.agent_history
        }


def save_interaction(
    conversation_id: UUID,
    user_input: str,
    assistant_response: str,
    agent_history: list
) -> dict:

    with SessionLocal.begin() as session:

        conversation = session.get(
            Conversation,
            conversation_id
        )

        if conversation is None:
            raise LookupError("Conversation not found.")

        if conversation.title == "New conversation":
            conversation.title = user_input[:80]

        conversation.agent_history = agent_history

        user_message = Message(
            conversation_id=conversation_id,
            role="user",
            content=user_input
        )

        assistant_message = Message(
            conversation_id=conversation_id,
            role="assistant",
            content=assistant_response
        )

        session.add_all([
            user_message,
            assistant_message
        ])

        session.flush()
        session.refresh(conversation)

        return {
            "conversation_id": conversation_id,
            "title": conversation.title,
            "user_message": serialize_message(user_message),
            "assistant_message": serialize_message(
                assistant_message
            )
        }


async def send_message(
    conversation_id: UUID,
    user_input: str,
    mcp_client: MCPClient,
    user_id: int
) -> dict:

    import asyncio

    state = await asyncio.to_thread(
        load_agent_state,
        conversation_id
    )

    requested_actions = []

    agent = AgentOrchestrator(
        mcp_client,
        tool_authorizer=build_web_authorizer(
            conversation_id,
            user_id,
            requested_actions
        ),
        additional_tools=APPLICATION_TOOL_SCHEMAS
    )

    agent.system_prompt = state["system_prompt"]
    agent.messages = state["agent_history"]

    try:

        user_input = agent.validate_input(user_input)

        response = await agent.run(user_input)

        agent_history = jsonable_encoder(
            agent.messages
        )

        interaction = await asyncio.to_thread(
            save_interaction,
            conversation_id,
            user_input,
            response,
            agent_history
        )

        interaction["pending_actions"] = requested_actions

        return interaction

    finally:

        await asyncio.to_thread(
            agent.client.client.close
        )