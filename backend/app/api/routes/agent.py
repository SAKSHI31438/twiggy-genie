import json
from uuid import uuid4

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Request
)
from fastapi.responses import StreamingResponse

from app.auth.dependencies import get_current_user

from app.schemas.agent import (
    AgentChatRequest,
    AgentChatResponse,
    ConfirmOrderRequest
)

from app.agent.genie_agent import (
    run_genie_agent,
    stream_genie_agent
)

from app.agent.mcp_client import call_mcp_tool


router = APIRouter()


def get_bearer_token(request: Request) -> str:
    authorization = request.headers.get(
        "Authorization",
        ""
    )

    scheme, separator, token = authorization.partition(" ")

    if (
        not separator
        or scheme.lower() != "bearer"
        or not token.strip()
    ):
        raise HTTPException(
            status_code=401,
            detail="Bearer token required"
        )

    return token.strip()


def sse_event(event: str, data: dict) -> str:
    """Format one Server-Sent Event."""
    payload = json.dumps(
        data,
        ensure_ascii=False,
        default=str
    )

    return f"event: {event}\ndata: {payload}\n\n"


# --------------------------------------------------
# NORMAL CHAT - EXISTING ENDPOINT
# --------------------------------------------------

@router.post(
    "/chat",
    response_model=AgentChatResponse
)
def chat_with_genie(
    payload: AgentChatRequest,
    request: Request,
    user: dict = Depends(get_current_user)
):

    token = get_bearer_token(request)

    conversation_id = (
        payload.conversation_id or str(uuid4())
    )

    try:
        result = run_genie_agent(
            user=user,
            access_token=token,
            conversation_id=conversation_id,
            message=payload.message
        )

        return AgentChatResponse(
            reply=result["reply"],
            conversation_id=conversation_id,
            confirmation_id=result.get("confirmation_id")
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Genie agent error: {str(error)}"
        )


# --------------------------------------------------
# SSE STREAMING CHAT - NEW ENDPOINT
# --------------------------------------------------

@router.post("/chat/stream")
def stream_chat_with_genie(
    payload: AgentChatRequest,
    request: Request,
    user: dict = Depends(get_current_user)
):

    token = get_bearer_token(request)

    conversation_id = (
        payload.conversation_id or str(uuid4())
    )

    def event_generator():

        # Send conversation ID immediately.
        yield sse_event(
            "connected",
            {
                "conversation_id": conversation_id
            }
        )

        for event in stream_genie_agent(
            user=user,
            access_token=token,
            conversation_id=conversation_id,
            message=payload.message
        ):
            event_name = event.get("event", "message")
            event_data = event.get("data", {})

            yield sse_event(
                event_name,
                event_data
            )

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )


# --------------------------------------------------
# CONFIRM ORDER - SEPARATE USER ACTION
# --------------------------------------------------

@router.post("/confirm-order")
def confirm_order(
    payload: ConfirmOrderRequest,
    request: Request,
    user: dict = Depends(get_current_user)
):

    if payload.confirmed is not True:
        raise HTTPException(
            status_code=400,
            detail="Explicit order confirmation is required"
        )

    token = get_bearer_token(request)

    try:
        result = call_mcp_tool(
            token,
            "place_order",
            {
                "confirmation_id": payload.confirmation_id
            }
        )

        # Return parsed JSON when MCP returns JSON text.
        if isinstance(result, str):
            try:
                result = json.loads(result)
            except (ValueError, TypeError):
                pass

        return {
            "message": "Order confirmation processed",
            "result": result
        }

    except Exception as error:
        raise HTTPException(
            status_code=400,
            detail=f"Unable to place order: {str(error)}"
        )