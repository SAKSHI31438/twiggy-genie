from datetime import datetime, timezone

from fastapi import HTTPException

from app.database.connection import db
from app.services.restaurant_service import (
    is_dish_allowed,
    is_dish_available,
)


carts = db["carts"]
dishes = db["dishes"]
restaurants = db["restaurants"]
users = db["users"]


def _now():
    return datetime.now(timezone.utc)


def get_cart(user_id):
    """Get the user's cart, creating an empty cart if necessary."""

    cart = carts.find_one({"user_id": user_id})

    if not cart:
        cart = {
            "user_id": user_id,
            "items": [],
            "updated_at": _now(),
        }
        carts.insert_one(cart)

    cart.pop("_id", None)
    return cart


def _validate_quantity(quantity):
    if (
        isinstance(quantity, bool)
        or not isinstance(quantity, int)
        or not 1 <= quantity <= 20
    ):
        raise HTTPException(
            status_code=400,
            detail="Quantity must be between 1 and 20",
        )


def _validate_dish_for_user(dish_id, user):
    """Revalidate dish, restaurant, diet and allergens on every cart change."""

    dish = dishes.find_one(
        {"id": dish_id},
        {"_id": 0},
    )

    if not dish:
        raise HTTPException(
            status_code=404,
            detail="Dish not found",
        )

    if not is_dish_available(dish):
        raise HTTPException(
            status_code=400,
            detail="This dish is currently unavailable",
        )

    restaurant = restaurants.find_one(
        {"id": dish["restaurant_id"]},
        {"_id": 0},
    )

    if not restaurant:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found",
        )

    if not restaurant.get("is_open", False):
        raise HTTPException(
            status_code=400,
            detail="Restaurant is currently closed",
        )

    if not is_dish_allowed(
        dish,
        user.get("diet", "veg"),
        user.get("allergens", []),
    ):
        raise HTTPException(
            status_code=400,
            detail="Dish violates your diet or allergen preferences",
        )

    return dish, restaurant


def add_item(user, dish_id, quantity):
    """Add a validated dish to the authenticated user's cart."""

    _validate_quantity(quantity)

    dish, restaurant = _validate_dish_for_user(
        dish_id,
        user,
    )

    user_id = user["id"]
    cart = get_cart(user_id)

    if cart["items"] and any(
        item["restaurant_id"] != restaurant["id"]
        for item in cart["items"]
    ):
        raise HTTPException(
            status_code=400,
            detail=(
                "Your cart already contains items from another restaurant. "
                "Clear it first."
            ),
        )

    existing = next(
        (
            item
            for item in cart["items"]
            if item["dish_id"] == dish_id
        ),
        None,
    )

    if existing:
        new_quantity = existing["quantity"] + quantity

        if new_quantity > 20:
            raise HTTPException(
                status_code=400,
                detail="Maximum quantity is 20",
            )

        existing["quantity"] = new_quantity
        existing["price"] = float(dish["price"])
        existing["name"] = dish["name"]

    else:
        cart["items"].append(
            {
                "dish_id": dish["id"],
                "restaurant_id": restaurant["id"],
                "name": dish["name"],
                "price": float(dish["price"]),
                "quantity": quantity,
            }
        )

    carts.update_one(
        {"user_id": user_id},
        {
            "$set": {
                "items": cart["items"],
                "updated_at": _now(),
            }
        },
    )

    return calculate_cart(user_id)


def remove_item(user_id, dish_id):
    """Remove one dish from the user's cart."""

    cart = carts.find_one({"user_id": user_id})

    if not cart:
        raise HTTPException(
            status_code=404,
            detail="Cart not found",
        )

    items = cart.get("items", [])

    updated_items = [
        item
        for item in items
        if item.get("dish_id") != dish_id
    ]

    if len(updated_items) == len(items):
        raise HTTPException(
            status_code=404,
            detail="Dish not found in cart",
        )

    carts.update_one(
        {"user_id": user_id},
        {
            "$set": {
                "items": updated_items,
                "updated_at": _now(),
            }
        },
    )

    return calculate_cart(user_id)


def update_quantity(user_id, dish_id, quantity):
    """Update quantity after revalidating the dish against the user profile."""

    _validate_quantity(quantity)

    cart = carts.find_one({"user_id": user_id})

    if not cart:
        raise HTTPException(
            status_code=404,
            detail="Cart not found",
        )

    user = users.find_one(
        {"id": user_id},
        {"_id": 0},
    )

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found",
        )

    dish, restaurant = _validate_dish_for_user(
        dish_id,
        user,
    )

    items = cart.get("items", [])

    if any(
        item.get("restaurant_id") != restaurant["id"]
        for item in items
    ):
        raise HTTPException(
            status_code=400,
            detail="Invalid restaurant in cart",
        )

    found = False

    for item in items:
        if item.get("dish_id") == dish_id:
            item["quantity"] = quantity
            item["price"] = float(dish["price"])
            item["name"] = dish["name"]
            found = True
            break

    if not found:
        raise HTTPException(
            status_code=404,
            detail="Dish not found in cart",
        )

    carts.update_one(
        {"user_id": user_id},
        {
            "$set": {
                "items": items,
                "updated_at": _now(),
            }
        },
    )

    return calculate_cart(user_id)


def calculate_cart(user_id):
    """Calculate cart totals on the backend."""

    cart = carts.find_one(
        {"user_id": user_id},
        {"_id": 0},
    )

    if not cart:
        return {
            "user_id": user_id,
            "items": [],
            "subtotal": 0,
            "delivery_fee": 0,
            "tax": 0,
            "total": 0,
        }

    items = cart.get("items", [])

    subtotal = sum(
        float(item["price"]) * int(item["quantity"])
        for item in items
    )

    delivery_fee = 30 if items else 0
    tax = round(subtotal * 0.05, 2)
    total = round(subtotal + delivery_fee + tax, 2)

    return {
        "user_id": user_id,
        "items": items,
        "subtotal": round(subtotal, 2),
        "delivery_fee": delivery_fee,
        "tax": tax,
        "total": total,
    }