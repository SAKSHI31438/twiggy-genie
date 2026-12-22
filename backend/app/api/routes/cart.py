
from fastapi import APIRouter, Depends
from app.auth.dependencies import get_current_user
from app.schemas.commerce import (
    AddCartItemRequest,
    UpdateCartItemRequest
)
from app.services.cart_service import (
    get_cart,
    add_item,
    remove_item,
    update_quantity,
    calculate_cart
)

router = APIRouter()


@router.get("/")
def view_cart(current_user: dict = Depends(get_current_user)):
    return calculate_cart(current_user["id"])


@router.post("/items")
def add_cart_item(
    data: AddCartItemRequest,
    current_user: dict = Depends(get_current_user)
):
    return add_item(
        current_user,
        data.dish_id,
        data.quantity
    )


@router.put("/items/{dish_id}")
def update_cart_item(
    dish_id: str,
    data: UpdateCartItemRequest,
    current_user: dict = Depends(get_current_user)
):
    return update_quantity(
        current_user["id"],
        dish_id,
        data.quantity
    )


@router.delete("/items/{dish_id}")
def delete_cart_item(
    dish_id: str,
    current_user: dict = Depends(get_current_user)
):
    return remove_item(current_user["id"], dish_id)


@router.delete("/")
def clear_cart(current_user: dict = Depends(get_current_user)):
    from app.database.connection import db

    db["carts"].update_one(
        {"user_id": current_user["id"]},
        {"$set": {"items": []}}
    )

    return {"message": "Cart cleared successfully"}
