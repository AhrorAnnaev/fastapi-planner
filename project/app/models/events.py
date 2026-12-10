from datetime import datetime, timezone
from typing import Optional
from beanie import Document
from pydantic import BaseModel, Field, HttpUrl

class Event(Document):
    title: str = Field(min_length=3, max_length=120)
    image: Optional[str] = None
    description: str = Field(default="", max_length=2000)
    tags: list[str] = Field(default_factory=list)
    location: str = Field(default="", max_length=250)
    starts_at: Optional[datetime] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    class Settings:
        name = "events"

class EventCreate(BaseModel):
    title: str = Field(min_length=3, max_length=120)
    image: Optional[str] = None
    description: str = Field(default="", max_length=2000)
    tags: list[str] = Field(default_factory=list)
    location: str = Field(default="", max_length=250)
    starts_at: Optional[datetime] = None

class EventUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=3, max_length=120)
    image: Optional[str] = None
    description: Optional[str] = Field(default=None, max_length=2000)
    tags: Optional[list[str]] = None
    location: Optional[str] = Field(default=None, max_length=250)
    starts_at: Optional[datetime] = None
