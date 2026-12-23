
from uuid import uuid4

from pydantic import BaseModel, Field


class AgentChatRequest(BaseModel):
    message: str = Field(
        min_length=1,
        max_length=3000
    )

    conversation_id: str | None = Field(
        default=None,
        max_length=100
    )


class AgentChatResponse(BaseModel):
    reply: str
    conversation_id: str
    confirmation_id: str | None = None


class ConfirmOrderRequest(BaseModel):
    confirmation_id: str = Field(min_length=1)
    confirmed: bool = False
    high_value_confirmed: bool = False