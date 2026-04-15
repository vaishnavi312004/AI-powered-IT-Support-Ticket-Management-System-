from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.core.security import create_access_token, hash_password, verify_password
from app.db.session import get_db
from app.models.user import User
from app.schemas.auth import AuthUserResponse, LoginRequest, RegisterRequest, TokenResponse
from app.services.profile_service import ensure_role_profile, user_to_auth_response

router = APIRouter()
VALID_ROLES = {"user", "agent", "admin"}


@router.post("/register", response_model=AuthUserResponse)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    role = payload.role.lower().strip()
    if role not in VALID_ROLES:
        raise HTTPException(status_code=400, detail="Invalid role")

    existing = db.scalar(select(User).where(User.email == payload.email))
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")

    user = User(
        name=payload.name,
        email=payload.email,
        password_hash=hash_password(payload.password),
        role=role,
        phone_number=payload.phone_number,
        address=payload.address,
        date_of_birth=payload.date_of_birth,
        profile_picture=payload.profile_picture,
    )
    db.add(user)
    db.flush()
    ensure_role_profile(db, user)
    if role == "agent" and user.agent_profile:
        user.agent_profile.skills = ",".join([s.strip() for s in payload.skills if s.strip()])
        user.agent_profile.experience_level = payload.experience_level
    if role == "admin" and user.admin_profile:
        user.admin_profile.department = payload.department
        user.admin_profile.access_level = payload.access_level
    db.commit()
    db.refresh(user)
    return user_to_auth_response(user)


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == payload.email))
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    token = create_access_token(str(user.id))
    return TokenResponse(access_token=token)


@router.get("/me", response_model=AuthUserResponse)
def me(current_user: User = Depends(get_current_user)):
    return user_to_auth_response(current_user)
