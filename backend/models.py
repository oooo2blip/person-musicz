from pydantic import BaseModel
from typing import Optional

class MusicBase(BaseModel):
    title: str
    artist: str
    album: Optional[str] = None
    cover_url: Optional[str] = None

class MusicCreate(MusicBase):
    pass

class MusicUpdate(BaseModel):
    title: Optional[str] = None
    artist: Optional[str] = None
    album: Optional[str] = None
    cover_url: Optional[str] = None

class Music(MusicBase):
    id: int

    class Config:
        orm_mode = True
