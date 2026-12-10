
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field
import sqlite3

from database.database import (
    create_user,
    get_user_by_username
)

from auth.security import (
    hash_password,
    verify_password,
    create_access_token
)


router = APIRouter(prefix="/auth", tags=["Authentication"])


class RegisterRequest(BaseModel):
    username: str = Field(min_length=3, max_length=30)
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    username: str = Field(min_length=3, max_length=30)
    password: str = Field(min_length=8, max_length=128)


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(request: RegisterRequest):

    username = request.username.strip()

    if not username:
        raise HTTPException(
            status_code=400,
            detail="Username cannot be empty"
        )

    if not username.replace("_", "").isalnum():
        raise HTTPException(
            status_code=400,
            detail="Username can contain only letters, numbers and underscores"
        )

    existing_user = get_user_by_username(username)

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Username already exists"
        )

    hashed_password = hash_password(request.password)

    try:
        user_id = create_user(
            username,
            hashed_password
        )
    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="Username already exists"
        )

    return {
        "message": "User registered successfully",
        "user_id": user_id,
        "username": username
    }


@router.post("/login")
async def login(request: LoginRequest):

    username = request.username.strip()

    user = get_user_by_username(username)

    if not user or not verify_password(
        request.password,
        user["password_hash"]
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )

    token = create_access_token(user["id"])

    return {
        "access_token": token,
        "token_type": "bearer",
        "user_id": user["id"],
        "username": user["username"]
    }
