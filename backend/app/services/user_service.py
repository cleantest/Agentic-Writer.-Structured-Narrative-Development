from datetime import datetime, timezone
from typing import Any, Dict, Optional
from bson import ObjectId
from bson.errors import InvalidId
from motor.motor_asyncio import AsyncIOMotorDatabase


async def create_user(db: AsyncIOMotorDatabase, *, name: str, age: int, email: str, password: str) -> str:
    doc = {
        "name": name,
        "age": age,
        "email": email,
        "password": password,
        "created_at": datetime.now(timezone.utc),
    }
    result = await db.users.insert_one(doc)
    return str(result.inserted_id)


async def find_user_by_email(db: AsyncIOMotorDatabase, email: str) -> Optional[Dict[str, Any]]:
    return await db.users.find_one({"email": email})


async def find_user_by_id(db: AsyncIOMotorDatabase, user_id: str) -> Optional[Dict[str, Any]]:
    try:
        oid = ObjectId(user_id)
    except (InvalidId, TypeError):
        return None
    return await db.users.find_one({"_id": oid})
