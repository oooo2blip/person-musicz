from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class UserBase(BaseModel):
    username: str

class UserCreate(UserBase):
    password: str

class User(UserBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None
    user_id: Optional[int] = None

class Tag(BaseModel):
    id: int
    name: str
    created_at: datetime

    class Config:
        from_attributes = True

class MusicBase(BaseModel):
    title: str
    artist: str
    album: Optional[str] = None
    cover_url: Optional[str] = None
    rating: Optional[int] = None
    tags: Optional[List[str]] = None
    comment: Optional[str] = None

class MusicCreate(MusicBase):
    pass

class MusicUpdate(BaseModel):
    title: Optional[str] = None
    artist: Optional[str] = None
    album: Optional[str] = None
    cover_url: Optional[str] = None
    rating: Optional[int] = None
    tags: Optional[List[str]] = None
    favorite: Optional[bool] = None
    comment: Optional[str] = None

class Music(MusicBase):
    id: int
    user_id: int
    created_at: datetime
    play_count: int = 0
    last_played_at: Optional[datetime] = None
    favorite: bool = False

    class Config:
        from_attributes = True

class PaginatedMusic(BaseModel):
    items: List[Music]
    total: int
    page: int
    page_size: int
    total_pages: int

class TagStats(BaseModel):
    name: str
    count: int

class RatingStats(BaseModel):
    rating: int
    count: int

class MonthlyTrend(BaseModel):
    month: str
    count: int

class PlayTopItem(BaseModel):
    id: int
    title: str
    artist: str
    play_count: int

class Analytics(BaseModel):
    total_music: int
    total_favorites: int
    avg_rating: float
    tag_stats: List[TagStats]
    rating_distribution: List[RatingStats]
    monthly_trend: List[MonthlyTrend]
    play_top10: List[PlayTopItem]
