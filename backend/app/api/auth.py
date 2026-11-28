from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.orm import Session

from app.auth import create_access_token, get_current_user
from app.db.models import User
from app.db.session import get_db
from app.services.progress_service import UserProfileDTO, progress_service
from app.services.user_service import authenticate_user, create_user, update_user

router = APIRouter(prefix="/api/auth", tags=["Authentication & User Profiles"])


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class SignupRequest(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class AuthResponse(BaseModel):
    token: str
    user: UserProfileDTO


@router.post("/signup", response_model=AuthResponse)
def signup(payload: SignupRequest, db: Session = Depends(get_db)) -> AuthResponse:
    name = payload.name.strip()
    if not name:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Name is required.")
    user = create_user(db, name=name, email=str(payload.email), password=payload.password)
    token = create_access_token(user.id)
    profile = progress_service.to_user_profile_dto(user, db)
    return AuthResponse(token=token, user=profile)


@router.post("/login", response_model=AuthResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> AuthResponse:
    user = authenticate_user(db, email=str(payload.email), password=payload.password)
    token = create_access_token(user.id)
    profile = progress_service.to_user_profile_dto(user, db)
    return AuthResponse(token=token, user=profile)


@router.post("/logout")
def logout() -> dict[str, str]:
    return {"message": "Successfully logged out."}


class UpdateProfileRequest(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    email: EmailStr | None = None
    current_password: str | None = Field(default=None, min_length=8, max_length=128)
    new_password: str | None = Field(default=None, min_length=8, max_length=128)


@router.get("/me", response_model=UserProfileDTO)
def me(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> UserProfileDTO:
    # refresh computed counts
    user = db.query(User).filter(User.id == current_user.id).first() or current_user
    return progress_service.to_user_profile_dto(user, db)


@router.patch("/me", response_model=UserProfileDTO)
def update_me(
    payload: UpdateProfileRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> UserProfileDTO:
    if not any([payload.name, payload.email, payload.new_password]):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No changes provided.")
    if payload.new_password and not payload.current_password:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Current password is required to set a new password.")
    if payload.email and not payload.current_password:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Current password is required to change email.")

    user = db.query(User).filter(User.id == current_user.id).first() or current_user
    updated = update_user(
        db,
        user=user,
        name=payload.name,
        email=str(payload.email) if payload.email else None,
        current_password=payload.current_password,
        new_password=payload.new_password,
    )
    return progress_service.to_user_profile_dto(updated, db)
