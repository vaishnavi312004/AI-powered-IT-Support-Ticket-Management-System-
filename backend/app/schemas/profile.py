from datetime import date, datetime

from pydantic import BaseModel, EmailStr, Field


class ProfileResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    role: str
    created_at: datetime
    phone_number: str | None
    address: str | None
    date_of_birth: date | None
    profile_picture: str | None
    skills: list[str] = Field(default_factory=list)
    experience_level: str | None = None
    tickets_resolved_count: int | None = None
    department: str | None = None
    access_level: str | None = None


class ProfileUpdateRequest(BaseModel):
    name: str | None = None
    phone_number: str | None = None
    address: str | None = None
    date_of_birth: date | None = None
    profile_picture: str | None = None
    skills: list[str] | None = None
    experience_level: str | None = None
    department: str | None = None
    access_level: str | None = None
