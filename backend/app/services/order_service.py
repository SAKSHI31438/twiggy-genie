
from datetime import datetime, timedelta, timezone
from uuid import uuid4
from fastapi import HTTPException
from pymongo import ReturnDocument

from app.database.connection import db
from app.services.cart_service import calculate_cart
from app.services.restaurant_service import (
    calculate_distance,
    calculate_delivery_eta,
    is_dish_allowed,
    is_dish_available
    
)

carts = db["carts"]
orders = db["orders"]
confirmations = db["confirmations"]
restaurants = db["restaurants"]
dishes = db["dishes"]


ORDER_STATUSES = [
    "PLACED",
    "ACCEPTED",
    "PREPARING",
    "OUT_FOR_DELIVERY",
    "DELIVERED"
]


def validate_cart(user):
    cart = carts.find_one({"user_id": user["id"]})

    if not cart or not cart.get("items"):
        raise HTTPException(400, "Your cart is empty")

    restaurant_ids = {
        item["restaurant_id"] for item in cart["items"]
    }

    if len(restaurant_ids) != 1:
        raise HTTPException(
            400,
            "All cart items must belong to one restaurant"
        )

    restaurant_id = next(iter(restaurant_ids))

    restaurant = restaurants.find_one(
        {"id": restaurant_id},
        {"_id": 0}
    )

    if not restaurant:
        raise HTTPException(404, "Restaurant not found")

    if not restaurant.get("is_open", False):
        raise HTTPException(
            400,
            "Restaurant is closed and cannot accept orders"
        )

    # Revalidate every item at preview/place time.
    for item in cart["items"]:
        dish = dishes.find_one(
            {"id": item["dish_id"]},
            {"_id": 0}
        )

        if not dish:
            raise HTTPException(400, "A cart item is no longer available")

        if dish["restaurant_id"] != restaurant_id:
            raise HTTPException(400, "Invalid restaurant in cart")

        if not is_dish_allowed(
            dish,
            user.get("diet", "veg"),
            user.get("allergens", [])
        ):
            raise HTTPException(
                400,
                f"{dish['name']} violates your dietary restrictions"
            )

        # Always use the current database price.
        item["price"] = float(dish["price"])
        item["name"] = dish["name"]

    if not is_dish_available(dish):
        raise HTTPException(
            400,
            f"{dish['name']} is currently unavailable"
        )

    carts.update_one(
        {"user_id": user["id"]},
        {"$set": {"items": cart["items"]}}
    )

    return cart, restaurant


def preview_order(user, delivery_lat=None, delivery_lng=None):
    cart, restaurant = validate_cart(user)
    totals = calculate_cart(user["id"])

    budget = user.get("budget")

    if budget is not None and totals["total"] > float(budget):
        raise HTTPException(
            400,
            f"Your order total ₹{totals['total']:.2f} exceeds your budget of ₹{float(budget):.2f}."
        )

    requires_additional_confirmation = totals["total"] > 2000

    distance = None
    eta = None

    if delivery_lat is not None and delivery_lng is not None:
        distance = calculate_distance(
            delivery_lat,
            delivery_lng,
            restaurant["lat"],
            restaurant["lng"]
        )

        prep_minutes = max(
            (
                dishes.find_one(
                    {"id": item["dish_id"]},
                    {"prep_minutes": 1}
                ) or {}
            ).get("prep_minutes", 20)
            for item in cart["items"]
        )

        eta = calculate_delivery_eta(prep_minutes, distance)

    confirmation_id = str(uuid4())
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=10)

    confirmation = {
        "confirmation_id": confirmation_id,
        "user_id": user["id"],
        "restaurant_id": restaurant["id"],
        "items": cart["items"],
        "totals": totals,
        "delivery_lat": delivery_lat,
        "delivery_lng": delivery_lng,
        "distance_km": round(distance, 2) if distance is not None else None,
        "eta_minutes": eta,
        "expires_at": expires_at,
        "created_at": datetime.now(timezone.utc),
        "used": False
    }

    confirmations.insert_one(confirmation)

    return {
        "confirmation_id": confirmation_id,
        "expires_at": expires_at,
        "restaurant": restaurant["name"],
        "items": cart["items"],
        "subtotal": totals["subtotal"],
        "delivery_fee": totals["delivery_fee"],
        "tax": totals["tax"],
        "total": totals["total"],
        "distance_km": confirmation["distance_km"],
        "eta_minutes": eta,
        "message": "Review your order and confirm before placing it.",
        "requires_additional_confirmation": requires_additional_confirmation,
    }


def place_order(user, confirmation_id, high_value_confirmed=False):
    confirmation = confirmations.find_one({
        "confirmation_id": confirmation_id,
        "user_id": user["id"]
    })

    if not confirmation:
        raise HTTPException(
            404,
            "Invalid confirmation ID"
        )

    if confirmation.get("used"):
        raise HTTPException(
            400,
            "This confirmation has already been used"
        )

    if confirmation["expires_at"] < datetime.now(timezone.utc):
        raise HTTPException(
            400,
            "Order confirmation has expired. Preview your order again."
        )

    if confirmation.get("requires_additional_confirmation", False):
        if high_value_confirmed is not True:
            raise HTTPException(
                400,
                "This order exceeds ₹2,000. A second confirmation is required."
            )

    # Validate current cart and restaurant again.
    cart, restaurant = validate_cart(user)

    if cart["items"] != confirmation["items"]:
        raise HTTPException(
            409,
            "Your cart changed after preview. Please preview again."
        )

    current_totals = calculate_cart(user["id"])
    budget = user.get("budget")

    if budget is not None and current_totals["total"] > float(budget):
        raise HTTPException(
            400,
            f"Order total ₹{current_totals['total']:.2f} exceeds your current budget of ₹{float(budget):.2f}."
        )

    if current_totals["total"] != confirmation["totals"]["total"]:
        raise HTTPException(
            409,
            "Order total changed after preview. Please preview again."
        )

    order_id = "ORD-" + uuid4().hex[:10].upper()
    now = datetime.now(timezone.utc)

    requires_high_value_confirmation = (
        confirmation["totals"]["total"] > 2000
    )

    if (
        requires_high_value_confirmation
        and high_value_confirmed is not True
    ):
        raise HTTPException(
            status_code=400,
            detail="This order exceeds ₹2,000. A second confirmation is required."
        )

    reserved_confirmation = confirmations.find_one_and_update(
        {
            "confirmation_id": confirmation_id,
            "user_id": user["id"],
            "used": False,
            "expires_at": {"$gt": now}
        },
        {
            "$set": {
                "used": True,
                "used_at": now
            }
        },
        return_document=ReturnDocument.AFTER
    )

    if not reserved_confirmation:
        raise HTTPException(
            409,
            "Confirmation is expired or has already been used"
        )

    order = {
        "order_id": order_id,
        "user_id": user["id"],
        "restaurant_id": restaurant["id"],
        "restaurant_name": restaurant["name"],
        "items": confirmation["items"],
        "subtotal": confirmation["totals"]["subtotal"],
        "delivery_fee": confirmation["totals"]["delivery_fee"],
        "tax": confirmation["totals"]["tax"],
        "total": confirmation["totals"]["total"],
        "distance_km": confirmation["distance_km"],
        "eta_minutes": confirmation["eta_minutes"],
        "status": "PLACED",
        "status_history": [
            {"status": "PLACED", "timestamp": now}
        ],
        "created_at": now,
        "updated_at": now,
        "cancel_reason": None
    }

    try:
        orders.insert_one(order)

        carts.update_one(
            {"user_id": user["id"]},
            {"$set": {"items": []}}
        )

    except Exception:
        confirmations.update_one(
            {
                "confirmation_id": confirmation_id,
                "user_id": user["id"],
                "used": True
            },
            {
                "$set": {"used": False},
                "$unset": {"used_at": ""}
            }
        )
        raise

    return {
        "message": "Order placed successfully",
        "order_id": order_id,
        "status": "PLACED",
        "total": order["total"]
    }


def cancel_order(user_id, order_id, reason):
    order = orders.find_one({
        "order_id": order_id,
        "user_id": user_id
    })

    if not order:
        raise HTTPException(404, "Order not found")

    if order["status"] not in ["PLACED", "ACCEPTED"]:
        raise HTTPException(
            400,
            "Order cannot be cancelled after preparation has started"
        )

    now = datetime.now(timezone.utc)

    result = orders.update_one(
        {
            "order_id": order_id,
            "user_id": user_id,
            "status": {"$in": ["PLACED", "ACCEPTED"]}
        },
        {
            "$set": {
                "status": "CANCELLED",
                "cancel_reason": reason,
                "updated_at": now
            },
            "$push": {
                "status_history": {
                    "status": "CANCELLED",
                    "timestamp": now
                }
            }
        }
    )

    if result.modified_count != 1:
        raise HTTPException(
            409,
            "Order status changed. Please check the order again."
        )

    return {
        "message": "Order cancelled successfully",
        "order_id": order_id,
        "status": "CANCELLED"
    }


def track_order(user_id, order_id):
    order = orders.find_one(
        {
            "order_id": order_id,
            "user_id": user_id
        },
        {"_id": 0}
    )

    if not order:
        raise HTTPException(404, "Order not found")

    return {
        "order_id": order["order_id"],
        "status": order["status"],
        "restaurant_name": order["restaurant_name"],
        "total": order["total"],
        "eta_minutes": order["eta_minutes"],
        "status_history": order["status_history"]
    }


def simulate_order_status(user_id, order_id):
    order = orders.find_one({
        "order_id": order_id,
        "user_id": user_id
    })

    if not order:
        raise HTTPException(404, "Order not found")

    current_status = order["status"]

    if current_status in ["DELIVERED", "CANCELLED"]:
        raise HTTPException(
            400,
            f"Order is already {current_status}"
        )

    current_index = ORDER_STATUSES.index(current_status)
    next_status = ORDER_STATUSES[current_index + 1]
    now = datetime.now(timezone.utc)

    result = orders.update_one(
        {
            "order_id": order_id,
            "user_id": user_id,
            "status": current_status
        },
        {
            "$set": {
                "status": next_status,
                "updated_at": now
            },
            "$push": {
                "status_history": {
                    "status": next_status,
                    "timestamp": now
                }
            }
        }
    )

    if result.modified_count != 1:
        raise HTTPException(
            409,
            "Order status changed. Track the order again."
        )

    return {
        "order_id": order_id,
        "previous_status": current_status,
        "current_status": next_status,
        "message": "Order status updated by simulator"
    }
