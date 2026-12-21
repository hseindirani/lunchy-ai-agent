from datetime import datetime
from uuid import UUID
from typing import Literal

from pydantic import BaseModel, Field


class SendMessageRequest(BaseModel):

    content: str = Field(
        min_length=1,
        max_length=2000
    )


class MessageResponse(BaseModel):

    id: int
    role: Literal["user", "assistant"]
    content: str
    created_at: datetime


class ConversationResponse(BaseModel):

    id: UUID
    title: str
    created_at: datetime
    updated_at: datetime


class ConversationDetailResponse(ConversationResponse):

    messages: list[MessageResponse]


class SendMessageResponse(BaseModel):

    conversation_id: UUID
    title: str
    user_message: MessageResponse
    assistant_message: MessageResponse