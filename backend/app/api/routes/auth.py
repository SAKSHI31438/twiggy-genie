
from uuid import uuid4

from fastapi import APIRouter, HTTPException, status

from app.database.connection import db
from app.schemas.user import SignupRequest, LoginRequest
from app.auth.security import (
    hash_password,
    verify_password,
    create_access_token,
)

router = APIRouter()
users_collection = db["users"]


@router.post("/signup", status_code=status.HTTP_201_CREATED)
def signup(data: SignupRequest):
    existing_user = users_collection.find_one(
        {"email": data.email}
    )

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Email is already registered",
        )

    user_id = str(uuid4())

    user = {
        "id": user_id,
        "name": data.name,
        "email": data.email,
        "password_hash": hash_password(data.password),
        "diet": data.diet,
        "allergens": data.allergens,
        "city": data.city,
        "budget": data.budget,
        "addresses": [],
    }

    users_collection.insert_one(user)

    token = create_access_token(user_id)

    return {
        "message": "Signup successful",
        "access_token": token,
        "token_type": "bearer",
        "user": {
            key: value
            for key, value in user.items()
            if key not in ("_id", "password_hash")
        },
    }


@router.post("/login")
def login(data: LoginRequest):
    email = data.email.strip().lower()

    user = users_collection.find_one({"email": email})

    if not user or not verify_password(
        data.password,
        user["password_hash"],
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password",
        )

    token = create_access_token(user["id"])

    return {
        "message": "Login successful",
        "access_token": token,
        "token_type": "bearer",
    }
