from uuid import UUID
from contextlib import asynccontextmanager

from fastapi import HTTPException


active_conversations: set[UUID] = set()


@asynccontextmanager
async def protect_conversation(conversation_id: UUID):

    if conversation_id in active_conversations:

        raise HTTPException(
            status_code=409,
            detail="This conversation is currently processing a request."
        )

    active_conversations.add(conversation_id)

    try:
        yield

    finally:
        active_conversations.discard(conversation_id)