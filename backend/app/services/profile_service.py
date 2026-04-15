from sqlalchemy.orm import Session

from app.models.admin_profile import AdminProfile
from app.models.agent_profile import AgentProfile
from app.models.user import User
from app.schemas.auth import AuthUserResponse
from app.schemas.profile import ProfileResponse, ProfileUpdateRequest


def _parse_skills(skills_raw: str | None) -> list[str]:
    if not skills_raw:
        return []
    return [item.strip() for item in skills_raw.split(",") if item.strip()]


def ensure_role_profile(db: Session, user: User) -> None:
    if user.role == "agent" and user.agent_profile is None:
        db.add(AgentProfile(user_id=user.id, skills=""))
    if user.role == "admin" and user.admin_profile is None:
        db.add(AdminProfile(user_id=user.id))


def user_to_profile_response(user: User) -> ProfileResponse:
    return ProfileResponse(
        id=user.id,
        name=user.name,
        email=user.email,
        role=user.role,
        created_at=user.created_at,
        phone_number=user.phone_number,
        address=user.address,
        date_of_birth=user.date_of_birth,
        profile_picture=user.profile_picture,
        skills=_parse_skills(user.agent_profile.skills if user.agent_profile else None),
        experience_level=user.agent_profile.experience_level if user.agent_profile else None,
        tickets_resolved_count=(
            user.agent_profile.tickets_resolved_count if user.agent_profile else None
        ),
        department=user.admin_profile.department if user.admin_profile else None,
        access_level=user.admin_profile.access_level if user.admin_profile else None,
    )


def user_to_auth_response(user: User) -> AuthUserResponse:
    profile = user_to_profile_response(user)
    return AuthUserResponse(**profile.model_dump())


def apply_profile_update(db: Session, user: User, payload: ProfileUpdateRequest) -> User:
    if payload.name is not None:
        user.name = payload.name
    if payload.phone_number is not None:
        user.phone_number = payload.phone_number
    if payload.address is not None:
        user.address = payload.address
    if payload.date_of_birth is not None:
        user.date_of_birth = payload.date_of_birth
    if payload.profile_picture is not None:
        user.profile_picture = payload.profile_picture

    ensure_role_profile(db, user)

    if user.role == "agent" and user.agent_profile:
        if payload.skills is not None:
            user.agent_profile.skills = ",".join([s.strip() for s in payload.skills if s.strip()])
        if payload.experience_level is not None:
            user.agent_profile.experience_level = payload.experience_level

    if user.role == "admin" and user.admin_profile:
        if payload.department is not None:
            user.admin_profile.department = payload.department
        if payload.access_level is not None:
            user.admin_profile.access_level = payload.access_level

    db.add(user)
    db.commit()
    db.refresh(user)
    return user
