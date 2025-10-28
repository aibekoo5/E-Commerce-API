from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from typing import List

from models.User import User
from schemas.user import UserInDB, UserUpdate
from services.auth import get_current_active_user, get_current_admin_user
from services.user import get_users, get_user, update_user, delete_user, upload_profile_picture
from database import get_db

router = APIRouter()

@router.get("/", response_model=List[UserInDB])
def read_users(skip: int = 0, limit: int = 100, db: Session = Depends(get_db), current_user: User = Depends(get_current_admin_user)):
    users = get_users(db, skip=skip, limit=limit)
    return users

@router.get("/me", response_model=UserInDB)
def read_user_me(current_user: User = Depends(get_current_active_user)):
    return current_user

@router.get("/{user_id}", response_model=UserInDB)
def read_user(user_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_admin_user)):
    db_user = get_user(db, user_id=user_id)
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return db_user

@router.put("/me", response_model=UserInDB)
def update_user_me(
        user_update: UserUpdate,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_active_user)
):
    updated_user = update_user(db, current_user.id, user_update)
    return updated_user

@router.delete("/{user_id}")
def delete_user_(
        user_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_admin_user)
):
    db_user = get_user(db, user_id=user_id)
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    delete_user(db, user_id=user_id)
    return {"ok": True}

@router.post("/me/profile-picture", response_model=UserInDB)
async def upload_user_profile_picture(
        file: UploadFile = File(...),
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_active_user)
):
    return await upload_profile_picture(db, current_user, file)