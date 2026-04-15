from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.deps import require_roles
from app.db.session import get_db
from app.models.user import User
from app.schemas.analytics import AnalyticsResponse
from app.schemas.chatbot import AdminChatbotRequest, AdminChatbotResponse
from app.services.analytics_service import get_analytics
from app.services.chatbot_service import answer_admin_insight_question

router = APIRouter()


@router.get("/users")
def list_users(
    db: Session = Depends(get_db),
    _: User = Depends(require_roles("admin")),
):
    users = db.scalars(select(User).order_by(User.created_at.desc())).all()
    return [
        {
            "id": u.id,
            "name": u.name,
            "email": u.email,
            "role": u.role,
            "created_at": u.created_at,
        }
        for u in users
    ]


@router.get("/analytics", response_model=AnalyticsResponse)
def analytics(
    db: Session = Depends(get_db),
    _: User = Depends(require_roles("admin")),
):
    return get_analytics(db)


@router.post("/chatbot/insights", response_model=AdminChatbotResponse)
def admin_chatbot_insights(
    payload: AdminChatbotRequest,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles("admin")),
):
    answer = answer_admin_insight_question(db, payload.question)
    return AdminChatbotResponse(answer=answer)
