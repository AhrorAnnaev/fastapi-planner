"""Storage adapter: MongoDB/Beanie when DATABASE_URL is set, memory mode for tests/demo."""
from __future__ import annotations
from typing import Any
from bson import ObjectId
from beanie import init_beanie
from motor.motor_asyncio import AsyncIOMotorClient
from app.config import DATABASE_URL
from app.models.events import Event

class MemoryEventStore:
    def __init__(self): self.items: dict[str, dict[str, Any]] = {}
    async def list(self): return list(self.items.values())
    async def get(self, event_id: str): return self.items.get(event_id)
    async def create(self, data: dict):
        from uuid import uuid4
        row = {"id": str(uuid4()), **data}; self.items[row["id"]] = row; return row
    async def update(self, event_id: str, data: dict):
        row = self.items.get(event_id)
        if row is None: return None
        row.update({k:v for k,v in data.items() if v is not None}); return row
    async def delete(self, event_id: str): return self.items.pop(event_id, None) is not None
    async def close(self): pass

class MongoEventStore:
    def __init__(self, url: str):
        self.client = AsyncIOMotorClient(url, serverSelectionTimeoutMS=3000)
        self.database = self.client.get_default_database()
    async def connect(self):
        await self.client.admin.command("ping")
        await init_beanie(database=self.database, document_models=[Event])
    @staticmethod
    def serialize(item: Event):
        d = item.model_dump(mode="json"); d["id"] = str(item.id); d.pop("_id", None); return d
    async def list(self): return [self.serialize(x) for x in await Event.find_all().to_list()]
    async def get(self, event_id: str):
        if not ObjectId.is_valid(event_id): return None
        item = await Event.get(ObjectId(event_id)); return self.serialize(item) if item else None
    async def create(self, data: dict):
        item = Event(**data); await item.insert(); return self.serialize(item)
    async def update(self, event_id: str, data: dict):
        item = await Event.get(ObjectId(event_id)) if ObjectId.is_valid(event_id) else None
        if item is None: return None
        for key, value in data.items():
            if value is not None: setattr(item, key, value)
        await item.save(); return self.serialize(item)
    async def delete(self, event_id: str):
        item = await Event.get(ObjectId(event_id)) if ObjectId.is_valid(event_id) else None
        if item is None: return False
        await item.delete(); return True
    async def close(self): self.client.close()

def create_store(url: str = DATABASE_URL):
    if url == "memory://": return MemoryEventStore()
    if url.startswith("sqlite"): 
        from app.database.sql_store import SQLiteEventStore
        return SQLiteEventStore(url)
    return MongoEventStore(url)
