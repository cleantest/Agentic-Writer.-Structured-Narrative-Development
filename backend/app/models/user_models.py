from typing import Optional
from pydantic import BaseModel, EmailStr, Field, field_validator


def _is_gmail(email: str) -> bool:
    local, _, domain = email.lower().partition("@")
    return bool(local) and domain == "gmail.com"


class UserRegister(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    age: int = Field(..., ge=1, le=120)
    email: EmailStr
    password: str = Field(..., min_length=1, max_length=256)

    @field_validator("email", mode="before")
    @classmethod
    def normalise_email(cls, v: str) -> str:
        return v.strip().lower() if isinstance(v, str) else v

    @field_validator("email")
    @classmethod
    def must_be_gmail(cls, v: str) -> str:
        if not _is_gmail(v):
            raise ValueError("Registration is limited to Gmail addresses (@gmail.com)")
        return v


class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1, max_length=256)

    @field_validator("email", mode="before")
    @classmethod
    def normalise_email(cls, v: str) -> str:
        return v.strip().lower() if isinstance(v, str) else v


class UserPublic(BaseModel):
    id: str
    name: str
    age: int
    email: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserPublic


class TokenPayload(BaseModel):
    sub: Optional[str] = None
    email: Optional[str] = None
    name: Optional[str] = None
    age: Optional[int] = None
