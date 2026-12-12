import anthropic
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app import models
from app.agent import run_agent
from app.config import settings
from app.database import get_db
from app.dependencies import get_current_user

from app import models, services

router = APIRouter(prefix="/agent", tags=["agent"])


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)

    conversation_id: int | None = None


class ChatResponse(BaseModel):
    reply: str

    conversation_id: int


@router.post("/chat", response_model=ChatResponse)
def chat(
    body: ChatRequest,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    if not settings.anthropic_api_key:
        raise HTTPException(status_code=503, detail="Agent is not configured")

    if (
        services.request_in_last_minute(db, current_user)
        >= settings.rate_limit_per_minute
    ):
        raise HTTPException(
            status_code=429,
            detail="Too many requests, slow down",
            headers={"Retry-After": "60"},
        )
    if services.tokens_used_today(db, current_user) >= settings.daily_token_limit:
        raise HTTPException(
            status_code=429, detail="Daily token limit reached, try again tomorrow"
        )

    if body.conversation_id is None:
        conversation = services.create_conversation(db, current_user)
        history = []
    else:
        conversation = services.get_conversation_for_user(
            db, current_user, body.conversation_id
        )
        if conversation is None:
            raise HTTPException(status_code=404, detail="Conversation not found")
        history = services.load_history(db, conversation)

    try:
        result = run_agent(body.message, db, current_user, history)
    except anthropic.APIError:
        services.record_usage(db, current_user, 0, 0)
        raise HTTPException(
            status_code=502, detail="The AI service is unavailable, try again later"
        )

    services.record_usage(db, current_user, result.input_tokens, result.output_tokens)
    services.save_exchange(db, conversation, body.message, result.reply)
    return ChatResponse(reply=result.reply, conversation_id=conversation.id)
