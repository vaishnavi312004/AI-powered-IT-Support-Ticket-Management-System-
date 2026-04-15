from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.core.deps import get_current_user
from app.models.user import User
from app.services.chatbot_service import handle_chat

router = APIRouter()

class ChatRequest(BaseModel):
    message: str


@router.post("")
def support_ai_chat(
    payload: ChatRequest,
    current_user: User = Depends(get_current_user),
):
    return handle_chat(
        message=payload.message,
        role=current_user.role,
    )