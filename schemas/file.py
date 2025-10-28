from datetime import datetime
from pydantic import BaseModel

class FileBase(BaseModel):
    filename: str
    content_type: str
    size: int

class FileCreate(FileBase):
    pass

class FileInDB(FileBase):
    id: int
    owner_id: int
    filepath: str
    version: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True