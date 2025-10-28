from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import ValidationError
from sqlalchemy.orm import Session
from datetime import timedelta

from core.security import create_access_token
from core.config import settings
from schemas.user import Token, UserCreate, UserInDB, PasswordResetRequest, PasswordReset
from services.auth import authenticate_user
from services.email import send_password_reset_email
from services.user import create_user, get_user_by_email, update_user_password
from database import get_db

router = APIRouter()

@router.post("/register", response_model=UserInDB)
async def register(user_data: UserCreate, db: Session = Depends(get_db)):
    db_user = get_user_by_email(db, email=user_data.email)
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    return create_user(db=db, user=user_data)


@router.post("/login", response_model=Token)
async def login(form_data: Annotated[OAuth2PasswordRequestForm, Depends()], db: Session = Depends(get_db)):
    user = authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}


@router.post("/password-reset-request")
async def password_reset_request(password_reset: PasswordResetRequest, db: Session = Depends(get_db)):
    user = get_user_by_email(db, email=password_reset.email)
    if not user:
        raise HTTPException(
            status_code=404,
            detail="The user with this email does not exist in the system.",
        )
    token = send_password_reset_email(email=password_reset.email, db=db)
    return {"msg": "Password reset email sent", "token": token}



@router.post("/password-reset")
async def password_reset(password_reset: PasswordReset, db: Session = Depends(get_db)):
    try:
        user = update_user_password(db, password_reset.token, password_reset.new_password)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid or expired token",
            )
        return {"message": "Password updated successfully"}
    except ValidationError as e:
        errors = []
        for error in e.errors():
            if error['loc'][0] == 'new_password':
                errors.append(error['msg'])
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={"detail": "Password validation failed", "errors": errors}
        )