import asyncio
import logging

from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Response,
    status
)

from api.dependencies import (
    require_roles,
    verify_request_origin,
    get_mcp_client,
    get_current_user
)

from api.concurrency import protect_conversation

from api.schemas.conversation import (
    SendMessageRequest,
    ConversationResponse,
    ConversationDetailResponse,
    SendMessageResponse,
    PendingActionResponse,
    ResolveActionRequest
)

from models.user import User

from services import conversation as conversation_service
from services import pending_action as action_service

from agent.exceptions import AgentError, AgentAPIError
from mcp_integration.client import MCPClient


router = APIRouter(
    dependencies=[
        Depends(require_roles("owner")),
        Depends(verify_request_origin)
    ]
)

logger = logging.getLogger("uvicorn.error")


@router.post(
    "/conversations",
    response_model=ConversationResponse,
    status_code=status.HTTP_201_CREATED
)
def create_conversation():

    return conversation_service.create_conversation()


@router.get(
    "/conversations",
    response_model=list[ConversationResponse]
)
def list_conversations():

    return conversation_service.list_conversations()


@router.get(
    "/conversations/{conversation_id}",
    response_model=ConversationDetailResponse
)
def get_conversation(conversation_id: UUID):

    try:

        return conversation_service.get_conversation(
            conversation_id
        )

    except LookupError as error:

        raise HTTPException(
            status_code=404,
            detail=str(error)
        ) from error


@router.post(
    "/conversations/{conversation_id}/messages",
    response_model=SendMessageResponse
)
async def send_message(
    conversation_id: UUID,
    request: SendMessageRequest,
    mcp_client: MCPClient = Depends(get_mcp_client),
    user: User = Depends(get_current_user)
):

    if not request.content.strip():

        raise HTTPException(
            status_code=422,
            detail="Please enter a message."
        )

    async with protect_conversation(conversation_id):

        try:

            return await conversation_service.send_message(
                conversation_id,
                request.content,
                mcp_client,
                user.id
            )

        except LookupError as error:

            raise HTTPException(
                status_code=404,
                detail=str(error)
            ) from error

        except AgentAPIError as error:

            logger.warning("Claude API request failed.")

            raise HTTPException(
                status_code=502,
                detail="The AI service is temporarily unavailable."
            ) from error

        except AgentError as error:

            raise HTTPException(
                status_code=400,
                detail=str(error)
            ) from error

        except Exception as error:

            logger.exception("Conversation request failed.")

            raise HTTPException(
                status_code=500,
                detail="Unable to process the conversation."
            ) from error


@router.get(
    "/conversations/{conversation_id}/actions",
    response_model=list[PendingActionResponse]
)
def list_actions(
    conversation_id: UUID,
    user: User = Depends(get_current_user)
):

    try:

        conversation_service.load_agent_state(
            conversation_id
        )

        return action_service.list_pending_actions(
            conversation_id,
            user.id
        )

    except LookupError as error:

        raise HTTPException(
            status_code=404,
            detail=str(error)
        ) from error


@router.post(
    "/conversations/{conversation_id}/actions/{action_id}/resolve",
    response_model=PendingActionResponse
)
async def resolve_action(
    conversation_id: UUID,
    action_id: UUID,
    request: ResolveActionRequest,
    user: User = Depends(get_current_user)
):

    async with protect_conversation(conversation_id):

        try:

            return await asyncio.to_thread(
                action_service.resolve_pending_action,
                action_id,
                conversation_id,
                user.id,
                request.confirmed
            )

        except LookupError as error:

            raise HTTPException(
                status_code=404,
                detail=str(error)
            ) from error

        except PermissionError as error:

            raise HTTPException(
                status_code=403,
                detail=str(error)
            ) from error

        except ValueError as error:

            raise HTTPException(
                status_code=409,
                detail=str(error)
            ) from error

        except Exception as error:

            logger.exception("Action resolution failed.")

            raise HTTPException(
                status_code=500,
                detail=(
                    "Unable to resolve the action. "
                    "Check its status before retrying."
                )
            ) from error


@router.delete(
    "/conversations/{conversation_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
async def delete_conversation(conversation_id: UUID):

    async with protect_conversation(conversation_id):

        try:

            await asyncio.to_thread(
                conversation_service.delete_conversation,
                conversation_id
            )

        except LookupError as error:

            raise HTTPException(
                status_code=404,
                detail=str(error)
            ) from error

        except ValueError as error:

            raise HTTPException(
                status_code=409,
                detail=str(error)
            ) from error

    return Response(
        status_code=status.HTTP_204_NO_CONTENT
    )