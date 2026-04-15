from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.db.session import get_db
from app.models.ticket import Ticket
from app.models.user import User
from app.schemas.chatbot import ChatbotRequest, ChatbotResponse
from app.services.chatbot_service import answer_ticket_question

router = APIRouter()


@router.post("/ticket", response_model=ChatbotResponse)
def ticket_chatbot(
    payload: ChatbotRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    ticket = db.get(Ticket, payload.ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    if current_user.role == "user" and ticket.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Cannot access another user's ticket")
    if current_user.role == "agent" and ticket.assigned_agent_id not in {None, current_user.id}:
        raise HTTPException(status_code=403, detail="Cannot access this ticket")

    return ChatbotResponse(answer=answer_ticket_question(ticket, payload.question))
