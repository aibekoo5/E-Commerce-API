from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from typing import List

from models.User import User
from schemas.file import FileInDB
from services.auth import get_current_active_user
from services.file import get_files, get_file, upload_file, delete_file, get_file_versions
from database import get_db

router = APIRouter()

@router.get("/", response_model=List[FileInDB])
def read_files(skip: int = 0, limit: int = 100, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    files = get_files(db, owner_id=current_user.id, skip=skip, limit=limit)
    return files

@router.get("/{file_id}", response_model=FileInDB)
def read_file(file_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    db_file = get_file(db, file_id=file_id)
    if db_file is None:
        raise HTTPException(status_code=404, detail="File not found")
    if db_file.owner_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Not authorized to access this file")
    return db_file

@router.get("/{file_id}/versions", response_model=List[FileInDB])
def read_file_versions(file_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    versions = get_file_versions(db, file_id=file_id)
    if not versions:
        raise HTTPException(status_code=404, detail="File not found")
    if versions[0].owner_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Not authorized to access this file")
    return versions

@router.post("/", response_model=FileInDB)
async def upload_new_file(
        file: UploadFile = File(...),
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_active_user)
):
    return await upload_file(db, current_user.id, file)

@router.delete("/{file_id}")
def delete_existing_file(file_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_active_user)):
    db_file = get_file(db, file_id=file_id)
    if db_file is None:
        raise HTTPException(status_code=404, detail="File not found")
    if db_file.owner_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Not authorized to delete this file")
    delete_file(db, file_id=file_id)
    return {"ok": True}