from datetime import timedelta
import secrets

from sqlalchemy import func
from sqlalchemy.orm import Session
from core.config import settings
from models.User import PasswordResetToken


def send_password_reset_email(email: str, db: Session):
    token = secrets.token_urlsafe(32)
    expires_at = func.now() + timedelta(minutes=settings.RESET_TOKEN_EXPIRE_MINUTES)

    reset_token = PasswordResetToken(
        email=email,
        token=token,
        expires_at=expires_at
    )
    db.add(reset_token)
    db.commit()
    return token
