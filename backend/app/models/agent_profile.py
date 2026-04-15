from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base 


class AgentProfile(Base):
    __tablename__ = "agent_profiles"

    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), primary_key=True)
    skills: Mapped[str] = mapped_column(String(255), nullable=False, default="")
    experience_level: Mapped[str | None] = mapped_column(String(50), nullable=True)
    tickets_resolved_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    user = relationship("User", back_populates="agent_profile")
