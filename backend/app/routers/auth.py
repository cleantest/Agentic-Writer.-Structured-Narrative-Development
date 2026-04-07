from fastapi import APIRouter, HTTPException, status
from pymongo.errors import DuplicateKeyError

from app.auth.deps import CurrentUserDep, DatabaseDep
from app.auth.security import create_access_token
from app.models.user_models import TokenResponse, UserLogin, UserPublic, UserRegister
from app.services import user_service

router = APIRouter(prefix="/auth", tags=["auth"])


def _to_public(doc: dict) -> UserPublic:
    return UserPublic(id=str(doc["_id"]), name=doc["name"], age=int(doc["age"]), email=doc["email"])


@router.post("/register", response_model=TokenResponse)
async def register(body: UserRegister, db: DatabaseDep) -> TokenResponse:
    existing = await user_service.find_user_by_email(db, body.email)
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="An account with this email already exists")
    try:
        user_id = await user_service.create_user(
            db,
            name=body.name.strip(),
            age=body.age,
            email=body.email,
            password=body.password,
        )
    except DuplicateKeyError:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="An account with this email already exists")

    user = await user_service.find_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Registration failed")

    token = create_access_token(user_id=user_id, email=user["email"], name=user["name"], age=int(user["age"]))
    return TokenResponse(access_token=token, user=_to_public(user))


@router.post("/login", response_model=TokenResponse)
async def login(body: UserLogin, db: DatabaseDep) -> TokenResponse:
    user = await user_service.find_user_by_email(db, body.email)
    if not user or user.get("password") != body.password:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect email or password")

    user_id = str(user["_id"])
    token = create_access_token(user_id=user_id, email=user["email"], name=user["name"], age=int(user["age"]))
    return TokenResponse(access_token=token, user=_to_public(user))


@router.get("/me", response_model=UserPublic)
async def me(current_user: CurrentUserDep) -> UserPublic:
    return _to_public(current_user)
