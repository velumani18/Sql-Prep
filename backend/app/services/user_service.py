from datetime import date
from uuid import uuid4

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.auth import hash_password, verify_password
from app.db.models import User


DEFAULT_AVATAR_URL = "https://media.istockphoto.com/id/1337144146/vector/default-avatar-profile-icon-vector.jpg?s=612x612&w=0&k=20&c=BIbFwuv7FxTWvh5S3vB6bkT0Qv8Vn8N5Ffseq84ClGI="


def _default_avatar(_name: str) -> str:
    return DEFAULT_AVATAR_URL


def create_user(db: Session, *, name: str, email: str, password: str) -> User:
    normalized_email = email.strip().lower()
    existing = db.query(User).filter(User.email == normalized_email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )

    user = User(
        id=f"usr-{uuid4().hex[:12]}",
        email=normalized_email,
        name=name.strip(),
        password_hash=hash_password(password),
        avatar_url=_default_avatar(name),
        xp=0,
        streak_days=0,
        longest_streak=0,
        last_activity_date=date.today().isoformat(),
        level_title="SQL Apprentice",
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def authenticate_user(db: Session, *, email: str, password: str) -> User:
    normalized_email = email.strip().lower()
    user = db.query(User).filter(User.email == normalized_email).first()
    if not user or not verify_password(password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )
    return user
