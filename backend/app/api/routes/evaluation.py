
from uuid import uuid4

from fastapi import APIRouter

from app.database.connection import db
from app.schemas.user import EvaluationTokenRequest
from app.auth.security import create_access_token

router = APIRouter()
users_collection = db["users"]


@router.post("/token")
def create_evaluation_token(data: EvaluationTokenRequest):
    user_id = str(uuid4())

    user = {
        "id": user_id,
        "name": "Evaluation User",
        "email": f"eval_{user_id}@twiggy.local",
        "password_hash": None,
        "diet": data.diet,
        "allergens": data.allergens,
        "city": data.city,
        "budget": data.budget,
        "addresses": [],
        "is_evaluation_user": True,
    }

    users_collection.insert_one(user)

    token = create_access_token(user_id)

    return {
        "access_token": token,
        "token_type": "bearer",
        "user_id": user_id,
        "profile": {
            "diet": data.diet,
            "allergens": data.allergens,
            "city": data.city,
            "budget": data.budget,
        },
    }
