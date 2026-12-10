"""Альтернативная SQLModel-модель для демонстрационной ветки ПЗ №7."""
from typing import Optional
from sqlmodel import SQLModel, Field, Column, JSON

class SQLEvent(SQLModel, table=True):
    __tablename__ = "events"
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str = Field(index=True, min_length=3, max_length=120)
    image: Optional[str] = None
    description: str = ""
    tags: list[str] = Field(default_factory=list, sa_column=Column(JSON))
    location: str = ""
