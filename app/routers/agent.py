import anthropic 
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app import models
from app.agent import run_agent
from app.config import settings
from app.database import get_db
from app.dependencies import get_current_user

router = APIRouter(prefix="/agent", tags=["agent"])

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)

class ChatResponse(BaseModel):
    reply: str

@router.post("/chat", response_model=ChatResponse)
def chat(body: ChatRequest, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    if not settings.anthropic_api_key:
        raise   HTTPException(status_code=504, detail="Agent is not configured")
    try:
        reply = run_agent(body.message, db, current_user)
    except anthropic.APIError:
        raise HTTPException(
            status_code=502, detail="The AI service is unvavailable, try again later"
        )

    
    return ChatResponse(reply=reply)




