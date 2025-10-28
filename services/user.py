import os
import uuid
from datetime import datetime

from fastapi import UploadFile
from sqlalchemy import func
from sqlalchemy.orm import Session
from core.security import get_password_hash
from models.User import User, PasswordResetToken
from schemas.user import UserCreate, UserUpdate
import shutil


def get_user(db: Session, user_id: int):
    return db.query(User).filter(User.id == user_id).first()


def get_user_by_email(db: Session, email: str):
    return db.query(User).filter(User.email == email).first()


def get_users(db: Session, skip: int = 0, limit: int = 100):
    return db.query(User).offset(skip).limit(limit).all()


def create_user(db: Session, user: UserCreate):
    hashed_password = get_password_hash(user.password)
    db_user = User(
        email=user.email,
        username=user.username,
        hashed_password=hashed_password,
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def update_user(db: Session, user_id: int, user_update: UserUpdate):
    db_user = get_user(db, user_id=user_id)
    if not db_user:
        return None

    update_data = user_update.model_dump(exclude_unset=True)
    if "password" in update_data:
        hashed_password = get_password_hash(update_data["password"])
        update_data["hashed_password"] = hashed_password
        del update_data["password"]

    for field, value in update_data.items():
        setattr(db_user, field, value)

    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def delete_user(db: Session, user_id: int):
    db_user = get_user(db, user_id=user_id)
    if not db_user:
        return False
    db.delete(db_user)
    db.commit()
    return True


async def upload_profile_picture(db: Session, user: User, file: UploadFile):
    os.makedirs("static/profile_pictures", exist_ok=True)

    file_ext = os.path.splitext(file.filename)[1]
    filename = f"{uuid.uuid4()}{file_ext}"
    filepath = f"static/profile_pictures/{filename}"

    with open(filepath, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    if user.profile_picture:
        try:
            os.remove(user.profile_picture)
        except:
            pass

    user.profile_picture = filepath
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def update_user_password(db: Session, token: str, new_password: str) -> User | None:
    reset_token = db.query(PasswordResetToken).filter(
        PasswordResetToken.token == token,
        PasswordResetToken.expires_at >= func.now(),
        PasswordResetToken.used == False
    ).first()

    if not reset_token:
        return None

    user = db.query(User).filter(User.email == reset_token.email).first()
    if not user:
        return None

    try:
        user.hashed_password = get_password_hash(new_password)
        reset_token.used = True
        db.commit()
        return user
    except Exception:
        db.rollback()
        return None