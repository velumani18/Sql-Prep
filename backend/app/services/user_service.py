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
        streak_days=1,
        longest_streak=1,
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


def update_user(db: Session, *, user: User, name: str | None = None, email: str | None = None, current_password: str | None = None, new_password: str | None = None) -> User:
    if email or new_password:
        if not current_password:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Current password is required to change email or password.",
            )
        if not verify_password(current_password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Current password is incorrect.",
            )

    if name is not None:
        cleaned = name.strip()
        if len(cleaned) < 2:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Name must be at least 2 characters.")
        user.name = cleaned

    if email is not None:
        normalized_email = email.strip().lower()
        if normalized_email != user.email:
            existing = db.query(User).filter(User.email == normalized_email, User.id != user.id).first()
            if existing:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="An account with this email already exists.",
                )
            user.email = normalized_email

    if new_password is not None:
        if len(new_password) < 8:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="New password must be at least 8 characters.")
        user.password_hash = hash_password(new_password)

    # Ensure streak is never 0
    if (user.streak_days or 0) < 1:
        user.streak_days = 1
    if (user.longest_streak or 0) < 1:
        user.longest_streak = max(1, user.streak_days)

    db.add(user)
    db.commit()
    db.refresh(user)
    return user
