from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.profile import ProfileResponse, ProfileUpdateRequest
from app.services.profile_service import apply_profile_update, ensure_role_profile, user_to_profile_response

router = APIRouter()


@router.get("", response_model=ProfileResponse)
def get_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    ensure_role_profile(db, current_user)
    db.commit()
    db.refresh(current_user)
    return user_to_profile_response(current_user)


@router.put("/update", response_model=ProfileResponse)
def update_profile(
    payload: ProfileUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    user = apply_profile_update(db, current_user, payload)
    return user_to_profile_response(user)
