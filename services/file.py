import os
import uuid
from sqlalchemy.orm import Session
from fastapi import UploadFile
from models.File import File


def get_file(db: Session, file_id: int):
    return db.query(File).filter(File.id == file_id).first()


def get_files(db: Session, owner_id: int, skip: int = 0, limit: int = 100):
    return db.query(File).filter(File.owner_id == owner_id).offset(skip).limit(limit).all()


def get_file_versions(db: Session, file_id: int):
    current_file = get_file(db, file_id)
    if not current_file:
        return []

    versions = [current_file]
    while current_file.previous_version_id:
        current_file = get_file(db, current_file.previous_version_id)
        versions.append(current_file)

    return versions


async def upload_file(db: Session, owner_id: int, file: UploadFile):
    os.makedirs("static/uploads", exist_ok=True)
    file_ext = os.path.splitext(file.filename)[1]
    filename = f"{uuid.uuid4()}{file_ext}"
    filepath = f"static/uploads/{filename}"

    with open(filepath, "wb") as buffer:
        content = await file.read()
        buffer.write(content)

    existing_file = db.query(File).filter(
        File.owner_id == owner_id,
        File.filename == file.filename
    ).first()

    if existing_file:
        db_file = File(
            owner_id=owner_id,
            filename=file.filename,
            filepath=filepath,
            content_type=file.content_type,
            size=len(content),
            version=existing_file.version + 1,
            previous_version_id=existing_file.id
        )
    else:
        db_file = File(
            owner_id=owner_id,
            filename=file.filename,
            filepath=filepath,
            content_type=file.content_type,
            size=len(content)
        )
    db.add(db_file)
    db.commit()
    db.refresh(db_file)
    return db_file

def delete_file(db: Session, file_id: int):
    db_file = get_file(db, file_id=file_id)
    if not db_file:
        return False

    try:
        os.remove(db_file.filepath)
    except:
        pass

    db.delete(db_file)
    db.commit()
    return True