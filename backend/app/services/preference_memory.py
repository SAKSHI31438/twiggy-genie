
from datetime import datetime, timezone
from typing import Any
import re

from app.database.connection import db


preferences_collection = db["user_preferences"]
orders_collection = db["orders"]


def ensure_preference_indexes():
    """Create indexes for user-specific preference memory."""
    preferences_collection.create_index(
        "user_id",
        unique=True,
    )

    orders_collection.create_index([
        ("user_id", 1),
        ("created_at", -1),
    ])


def _user_id_string(user_id: Any) -> str:
    return str(user_id)


def _normalise_text(value: Any) -> str:
    return str(value or "").strip()


def _extract_order_items(order: dict) -> list[dict]:
    """Extract useful dish information from an order document."""

    raw_items = order.get("items", [])

    if not isinstance(raw_items, list):
        return []

    result = []

    for item in raw_items:
        if not isinstance(item, dict):
            continue

        name = (
            item.get("name")
            or item.get("dish_name")
            or item.get("title")
        )

        if not name:
            continue

        result.append({
            "dish_id": str(
                item.get("dish_id")
                or item.get("id")
                or ""
            ),
            "name": _normalise_text(name),
            "quantity": item.get("quantity", 1),
            "price": item.get("price"),
        })

    return result


def get_recent_orders(
    user_id: Any,
    restaurant_name: str | None = None,
    limit: int = 5,
) -> dict:
    """
    Retrieve recent orders belonging only to the authenticated user.
    Optionally filter by restaurant name.
    """

    uid = _user_id_string(user_id)

    query = {
        "user_id": uid,
    }

    if restaurant_name:
        query["restaurant_name"] = {
            "$regex": re.escape(restaurant_name.strip()),
            "$options": "i",
        }

    orders = list(
        orders_collection.find(
            query,
            {
                "_id": 0,
                "order_id": 1,
                "restaurant_name": 1,
                "items": 1,
                "total": 1,
                "created_at": 1,
                "status": 1,
            },
        )
        .sort("created_at", -1)
        .limit(max(1, min(int(limit), 10)))
    )

    result = []

    for order in orders:
        result.append({
            "order_id": order.get("order_id"),
            "restaurant_name": order.get("restaurant_name"),
            "items": _extract_order_items(order),
            "total": order.get("total"),
            "created_at": order.get("created_at"),
            "status": order.get("status"),
        })

    return {
        "count": len(result),
        "orders": result,
    }


def get_favorite_dishes(user_id: Any) -> dict:
    """Retrieve favourite dishes saved by this user."""

    uid = _user_id_string(user_id)

    document = preferences_collection.find_one(
        {"user_id": uid},
        {"_id": 0},
    )

    if not document:
        return {
            "count": 0,
            "favorites": [],
        }

    favorites = document.get("favorite_dishes", [])

    return {
        "count": len(favorites),
        "favorites": favorites,
    }


def save_favorite_dish(
    user_id: Any,
    dish_id: str,
    dish_name: str,
    restaurant_name: str,
) -> dict:
    """
    Save a dish as a favourite for the authenticated user.
    This should only be called when the user explicitly requests it.
    """

    uid = _user_id_string(user_id)

    dish_id = _normalise_text(dish_id)
    dish_name = _normalise_text(dish_name)
    restaurant_name = _normalise_text(restaurant_name)

    if not dish_name or not restaurant_name:
        return {
            "success": False,
            "message": "Dish name and restaurant name are required.",
        }

    favorite = {
        "dish_id": dish_id,
        "dish_name": dish_name,
        "restaurant_name": restaurant_name,
        "saved_at": datetime.now(timezone.utc),
    }

    preferences_collection.update_one(
        {"user_id": uid},
        {
            "$setOnInsert": {
                "user_id": uid,
            },
            "$addToSet": {
                "favorite_dishes": favorite,
            },
            "$set": {
                "updated_at": datetime.now(timezone.utc),
            },
        },
        upsert=True,
    )

    return {
        "success": True,
        "message": f"{dish_name} from {restaurant_name} saved to favourites.",
    }


def get_usual_order(
    user_id: Any,
    restaurant_name: str,
) -> dict:
    """
    Find the most recent previous order from a requested restaurant.
    """

    history = get_recent_orders(
        user_id=user_id,
        restaurant_name=restaurant_name,
        limit=5,
    )

    if not history["orders"]:
        return {
            "found": False,
            "message": (
                f"No previous orders found from {restaurant_name}."
            ),
            "orders": [],
        }

    latest_order = history["orders"][0]

    return {
        "found": True,
        "restaurant_name": latest_order["restaurant_name"],
        "usual_items": latest_order["items"],
        "previous_total": latest_order["total"],
        "previous_order": latest_order,
    }
