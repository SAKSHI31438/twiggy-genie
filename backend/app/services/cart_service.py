
from datetime import datetime, timezone
from fastapi import HTTPException
from app.database.connection import db
from app.services.restaurant_service import is_dish_allowed

carts = db["carts"]
dishes = db["dishes"]
restaurants = db["restaurants"]


def get_cart(user_id):
    cart = carts.find_one({"user_id": user_id})

    if not cart:
        cart = {
            "user_id": user_id,
            "items": [],
            "updated_at": datetime.now(timezone.utc)
        }

        carts.insert_one(cart)

    cart.pop("_id", None)
    return cart


def add_item(user, dish_id, quantity):
    dish = dishes.find_one({"id": dish_id}, {"_id": 0})

    if not dish:
        raise HTTPException(404, "Dish not found")

    restaurant = restaurants.find_one(
        {"id": dish["restaurant_id"]},
        {"_id": 0}
    )

    if not restaurant:
        raise HTTPException(404, "Restaurant not found")

    if not restaurant.get("is_open", False):
        raise HTTPException(400, "Restaurant is currently closed")

    if not is_dish_allowed(
        dish,
        user.get("diet", "veg"),
        user.get("allergens", [])
    ):
        raise HTTPException(
            400,
            "Dish violates your diet or allergen preferences"
        )

    cart = get_cart(user["id"])

    if cart["items"] and any(
        item["restaurant_id"] != restaurant["id"]
        for item in cart["items"]
    ):
        raise HTTPException(
            400,
            "Your cart already contains items from another restaurant. Clear it first."
        )

    existing = next(
        (item for item in cart["items"] if item["dish_id"] == dish_id),
        None
    )

    if existing:
        existing["quantity"] += quantity

        if existing["quantity"] > 20:
            raise HTTPException(400, "Maximum quantity is 20")
    else:
        cart["items"].append({
            "dish_id": dish["id"],
            "restaurant_id": restaurant["id"],
            "name": dish["name"],
            "price": float(dish["price"]),
            "quantity": quantity
        })

    carts.update_one(
        {"user_id": user["id"]},
        {
            "$set": {
                "items": cart["items"],
                "updated_at": datetime.now(timezone.utc)
            }
        }
    )

    return calculate_cart(user["id"])


def remove_item(user_id, dish_id):
    cart = carts.find_one({"user_id": user_id})

    if not cart:
        raise HTTPException(404, "Cart not found")

    updated = [
        item for item in cart["items"]
        if item["dish_id"] != dish_id
    ]

    if len(updated) == len(cart["items"]):
        raise HTTPException(404, "Dish not found in cart")

    carts.update_one(
        {"user_id": user_id},
        {
            "$set": {
                "items": updated,
                "updated_at": datetime.now(timezone.utc)
            }
        }
    )

    return calculate_cart(user_id)


def update_quantity(user_id, dish_id, quantity):
    cart = carts.find_one({"user_id": user_id})

    if not cart:
        raise HTTPException(404, "Cart not found")

    found = False

    for item in cart["items"]:
        if item["dish_id"] == dish_id:
            item["quantity"] = quantity
            found = True
            break

    if not found:
        raise HTTPException(404, "Dish not found in cart")

    carts.update_one(
        {"user_id": user_id},
        {
            "$set": {
                "items": cart["items"],
                "updated_at": datetime.now(timezone.utc)
            }
        }
    )

    return calculate_cart(user_id)


def calculate_cart(user_id):
    cart = carts.find_one({"user_id": user_id})

    if not cart:
        return {
            "user_id": user_id,
            "items": [],
            "subtotal": 0,
            "delivery_fee": 0,
            "tax": 0,
            "total": 0
        }

    subtotal = sum(
        item["price"] * item["quantity"]
        for item in cart["items"]
    )

    delivery_fee = 30 if cart["items"] else 0
    tax = round(subtotal * 0.05, 2)
    total = round(subtotal + delivery_fee + tax, 2)

    return {
        "user_id": user_id,
        "items": cart["items"],
        "subtotal": round(subtotal, 2),
        "delivery_fee": delivery_fee,
        "tax": tax,
        "total": total
    }
