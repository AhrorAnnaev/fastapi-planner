from datetime import datetime, timezone
from enum import Enum
from typing import Optional
from beanie import Document
from pydantic import BaseModel, Field

class RideStatus(str, Enum):
    requested = 'requested'
    accepted = 'accepted'
    arrived = 'arrived'
    in_progress = 'in_progress'
    completed = 'completed'
    cancelled = 'cancelled'
    payment_failed = 'payment_failed'

class GeoPoint(BaseModel):
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    label: str = Field(default='', max_length=250)

class TariffSnapshot(BaseModel):
    code: str = Field(min_length=1, max_length=32)
    price: float = Field(ge=0)
    currency: str = 'RUB'

class RideCreate(BaseModel):
    passenger_id: str = Field(min_length=1, max_length=100)
    pickup: GeoPoint
    destination: GeoPoint
    tariff: TariffSnapshot
    idempotency_key: str = Field(min_length=8, max_length=128)

class Ride(Document):
    passenger_id: str
    driver_id: Optional[str] = None
    pickup: GeoPoint
    destination: GeoPoint
    tariff: TariffSnapshot
    status: RideStatus = RideStatus.requested
    idempotency_key: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    status_history: list[dict] = Field(default_factory=list)
    class Settings:
        name = 'rides'
        indexes = ['idempotency_key', 'passenger_id']

class RideStatusUpdate(BaseModel):
    status: RideStatus
