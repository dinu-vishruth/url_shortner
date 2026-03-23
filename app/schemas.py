from pydantic import BaseModel, HttpUrl
from datetime import datetime
from typing import List, Optional

class UserCreate(BaseModel):
    username: str
    password: str

class UserResponse(BaseModel):
    id: int
    username: str
    created_at: datetime

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class URLCreate(BaseModel):
    url: HttpUrl

class URLResponse(BaseModel):
    original_url: str
    short_code: str
    short_url: str

class URLStats(BaseModel):
    id: int
    original_url: str
    short_code: str
    clicks: int
    created_at: datetime

    class Config:
        from_attributes = True

class ClickStat(BaseModel):
    browser: Optional[str]
    os: Optional[str]
    device: Optional[str]
    timestamp: datetime

    class Config:
        from_attributes = True
