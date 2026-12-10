import os
from motor.motor_asyncio import AsyncIOMotorClient
from beanie import init_beanie
from app.models import Ride

DATABASE_URL = os.getenv('DATABASE_URL', 'mongodb://localhost:27017/taxigo_rides')
_client = None

async def connect_database():
    global _client
    _client = AsyncIOMotorClient(DATABASE_URL, serverSelectionTimeoutMS=3000)
    await _client.admin.command('ping')
    await init_beanie(database=_client.get_default_database(), document_models=[Ride])

async def close_database():
    if _client is not None:
        _client.close()
