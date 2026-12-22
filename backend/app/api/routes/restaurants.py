
from fastapi import APIRouter, Depends, HTTPException, Query
from app.auth.dependencies import get_current_user
from app.database.connection import db
from app.schemas.commerce import RestaurantSearchFilters
from app.services.restaurant_service import (
    search_restaurants,
    calculate_distance,
    calculate_delivery_eta
)

router = APIRouter()
restaurants_collection = db["restaurants"]
dishes_collection = db["dishes"]


@router.get("/")
def get_restaurants(
    name: str | None = None,
    city: str | None = None,
    cuisine: str | None = None,
    veg_type: str | None = None,
    min_rating: float | None = Query(default=None, ge=0, le=5),
    min_price: float | None = Query(default=None, ge=0),
    max_price: float | None = Query(default=None, ge=0),
    min_price_band: int | None = Query(default=None, ge=1, le=4),
    max_price_band: int | None = Query(default=None, ge=1, le=4),
    user_lat: float | None = None,
    user_lng: float | None = None,
    current_user: dict = Depends(get_current_user)
):
    filters = RestaurantSearchFilters(
        name=name,
        city=city,
        cuisine=cuisine,
        veg_type=veg_type,
        min_rating=min_rating,
        min_price=min_price,
        max_price=max_price,
        min_price_band=min_price_band,
        max_price_band=max_price_band
    )

    if (user_lat is None) != (user_lng is None):
        raise HTTPException(
            status_code=400,
            detail="Both user_lat and user_lng are required together"
        )

    restaurants = search_restaurants(filters, current_user)

    if user_lat is not None:
        for restaurant in restaurants:
            distance = calculate_distance(
                user_lat,
                user_lng,
                restaurant["lat"],
                restaurant["lng"]
            )

            restaurant["distance_km"] = round(distance, 2)

            allowed = list(
                dishes_collection.find(
                    {"restaurant_id": restaurant["id"]},
                    {"_id": 0}
                )
            )

            from app.services.restaurant_service import is_dish_allowed

            allowed = [
                dish for dish in allowed
                if is_dish_allowed(
                    dish,
                    current_user.get("diet", "veg"),
                    current_user.get("allergens", [])
                )
            ]

            prep = min(
                (dish["prep_minutes"] for dish in allowed),
                default=20
            )

            restaurant["delivery_eta_minutes"] = calculate_delivery_eta(
                prep, distance
            )

    return {
        "total": len(restaurants),
        "restaurants": restaurants
    }


@router.get("/{restaurant_id}")
def get_restaurant(
    restaurant_id: str,
    current_user: dict = Depends(get_current_user)
):
    restaurant = restaurants_collection.find_one(
        {"id": restaurant_id},
        {"_id": 0}
    )

    if not restaurant:
        raise HTTPException(404, "Restaurant not found")

    return restaurant
