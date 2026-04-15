from datetime import date, datetime

from pydantic import BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
    name: str
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)
    role: str = "user"
    phone_number: str | None = None
    address: str | None = None
    date_of_birth: date | None = None
    profile_picture: str | None = None
    skills: list[str] = Field(default_factory=list)
    experience_level: str | None = None
    department: str | None = None
    access_level: str | None = None


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=72)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class AuthUserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    role: str
    phone_number: str | None = None
    address: str | None = None
    date_of_birth: date | None = None
    profile_picture: str | None = None
    created_at: datetime
    skills: list[str] = Field(default_factory=list)
    experience_level: str | None = None
    tickets_resolved_count: int | None = None
    department: str | None = None
    access_level: str | None = None
