
from fastapi import APIRouter, Depends, HTTPException
from app.database.connection import db
from app.auth.dependencies import get_current_user
from app.services.restaurant_service import is_dish_allowed

router = APIRouter()

restaurants_collection = db["restaurants"]
dishes_collection = db["dishes"]


@router.get("/{restaurant_id}")
def get_menu(
    restaurant_id: str,
    current_user: dict = Depends(get_current_user)
):
    restaurant = restaurants_collection.find_one(
        {"id": restaurant_id},
        {"_id": 0}
    )

    if not restaurant:
        raise HTTPException(404, "Restaurant not found")

    dishes = list(
        dishes_collection.find(
            {"restaurant_id": restaurant_id},
            {"_id": 0}
        )
    )

    allowed_dishes = [
        dish for dish in dishes
        if is_dish_allowed(
            dish,
            current_user.get("diet", "veg"),
            current_user.get("allergens", [])
        )
    ]

    return {
        "restaurant_id": restaurant_id,
        "restaurant_name": restaurant["name"],
        "is_open": restaurant.get("is_open", False),
        "total_dishes": len(dishes),
        "available_dishes": len(allowed_dishes),
        "dishes": allowed_dishes
    }


@router.get("/dish/{dish_id}")
def get_dish(
    dish_id: str,
    current_user: dict = Depends(get_current_user)
):
    dish = dishes_collection.find_one(
        {"id": dish_id},
        {"_id": 0}
    )

    if not dish:
        raise HTTPException(404, "Dish not found")

    if not is_dish_allowed(
        dish,
        current_user.get("diet", "veg"),
        current_user.get("allergens", [])
    ):
        raise HTTPException(
            403,
            "This dish does not match your dietary preferences"
        )

    return dish
