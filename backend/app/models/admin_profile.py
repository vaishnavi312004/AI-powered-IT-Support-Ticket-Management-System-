from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base 


class AdminProfile(Base):
    __tablename__ = "admin_profiles"

    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), primary_key=True)
    department: Mapped[str | None] = mapped_column(String(120), nullable=True)
    access_level: Mapped[str | None] = mapped_column(String(50), nullable=True)

    user = relationship("User", back_populates="admin_profile")
