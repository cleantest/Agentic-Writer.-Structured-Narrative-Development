from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from pymongo.errors import ServerSelectionTimeoutError
from typing import Optional

from app.config import settings

_client: Optional[AsyncIOMotorClient] = None


async def connect_db() -> None:
    global _client
    _client = AsyncIOMotorClient(settings.mongodb_uri)
    try:
        await _client.admin.command("ping")
    except ServerSelectionTimeoutError as e:
        _client.close()
        _client = None
        raise RuntimeError(
            "Cannot reach MongoDB. Set MONGODB_URI in backend/.env or start local MongoDB."
        ) from e
    db = _client[settings.mongodb_db_name]
    await db.users.create_index("email", unique=True)


async def close_db() -> None:
    global _client
    if _client is not None:
        _client.close()
        _client = None


def get_database() -> AsyncIOMotorDatabase:
    if _client is None:
        raise RuntimeError("MongoDB client is not initialised")
    return _client[settings.mongodb_db_name]
