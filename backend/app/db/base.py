# app/db/base.py
from sqlalchemy.orm import declarative_base

Base = declarative_base()

# Import ALL models so SQLAlchemy registers them
from app.models.user import User
from app.models.ticket import Ticket
from app.models.admin_profile import AdminProfile
from app.models.agent_profile import AgentProfile
from app.models.knowledge_base import KnowledgeBase

__all__ = [
    "Base",
    "User",
    "Ticket",
    "AdminProfile",
    "AgentProfile",
    "KnowledgeBase",
]