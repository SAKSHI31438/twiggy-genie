
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException

from app.database.connection import db
from app.auth.dependencies import get_current_user
from app.schemas.user import (
    ProfileUpdateRequest,
    AddressSchema,
)

router = APIRouter()
users_collection = db["users"]


@router.get("/me")
def get_profile(
    current_user: dict = Depends(get_current_user),
):
    return current_user


@router.put("/me")
def update_profile(
    data: ProfileUpdateRequest,
    current_user: dict = Depends(get_current_user),
):
    updates = data.model_dump(exclude_unset=True, exclude_none=True)

    if not updates:
        raise HTTPException(
            status_code=400,
            detail="No profile fields provided",
        )

    users_collection.update_one(
        {"id": current_user["id"]},
        {"$set": updates},
    )

    updated_user = users_collection.find_one(
        {"id": current_user["id"]},
        {"_id": 0, "password_hash": 0},
    )

    return {
        "message": "Profile updated successfully",
        "user": updated_user,
    }


@router.post("/me/addresses")
def add_address(
    address: AddressSchema,
    current_user: dict = Depends(get_current_user),
):
    address_data = address.model_dump()
    address_data["address_id"] = str(uuid4())

    user_id = current_user["id"]

    if address_data["is_default"]:
        users_collection.update_one(
            {"id": user_id},
            {"$set": {"addresses.$[].is_default": False}},
        )
    elif not current_user.get("addresses"):
        address_data["is_default"] = True

    users_collection.update_one(
        {"id": user_id},
        {"$push": {"addresses": address_data}},
    )

    return {
        "message": "Address added successfully",
        "address": address_data,
    }


@router.delete("/me/addresses/{address_id}")
def delete_address(
    address_id: str,
    current_user: dict = Depends(get_current_user),
):
    result = users_collection.update_one(
        {"id": current_user["id"]},
        {"$pull": {"addresses": {"address_id": address_id}}},
    )

    if result.modified_count == 0:
        raise HTTPException(
            status_code=404,
            detail="Address not found",
        )

    return {"message": "Address deleted successfully"}
