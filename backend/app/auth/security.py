import time
from typing import Any, Dict
from jose import JWTError, jwt
from app.config import settings


def create_access_token(*, user_id: str, email: str, name: str, age: int) -> str:
    exp = int(time.time()) + settings.jwt_expire_minutes * 60
    payload: Dict[str, Any] = {
        "sub": user_id,
        "email": email,
        "name": name,
        "age": age,
        "exp": exp,
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def decode_access_token(token: str) -> Dict[str, Any]:
    return jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
