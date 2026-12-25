
from fastapi import APIRouter, Depends, HTTPException, Query

from app.auth.dependencies import get_current_user
from app.database.connection import db
from app.schemas.commerce import RestaurantSearchFilters
from app.services.restaurant_service import (
    search_restaurants,
    calculate_distance,
    calculate_delivery_eta,
    is_dish_allowed,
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
    user_lat: float | None = Query(default=None, ge=-90, le=90),
    user_lng: float | None = Query(default=None, ge=-180, le=180),
    radius_km: float = Query(default=10, ge=1, le=50),
    current_user: dict = Depends(get_current_user),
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
        max_price_band=max_price_band,
    )

    if (user_lat is None) != (user_lng is None):
        raise HTTPException(
            status_code=400,
            detail="Both user_lat and user_lng are required together",
        )

    restaurants = search_restaurants(filters, current_user)

    # All Restaurants mode:
    # Return the complete matching restaurant list.
    if user_lat is None:
        return {
            "total": len(restaurants),
            "restaurants": restaurants,
        }

    # Restaurants Near Me mode:
    nearby_restaurants = []

    for restaurant in restaurants:
        restaurant_lat = restaurant.get("lat")
        restaurant_lng = restaurant.get("lng")

        # Skip restaurants without valid coordinates.
        if restaurant_lat is None or restaurant_lng is None:
            continue

        try:
            distance = calculate_distance(
                float(user_lat),
                float(user_lng),
                float(restaurant_lat),
                float(restaurant_lng),
            )
        except (TypeError, ValueError):
            continue

        # Filter restaurants outside selected radius.
        if distance > radius_km:
            continue

        restaurant["distance_km"] = round(distance, 2)

        allowed_dishes = dishes_collection.find(
            {"restaurant_id": restaurant["id"]},
            {"_id": 0},
        )

        allowed_dishes = [
            dish
            for dish in allowed_dishes
            if is_dish_allowed(
                dish,
                current_user.get("diet", "veg"),
                current_user.get("allergens", []),
            )
        ]

        prep_minutes = min(
            (
                dish.get("prep_minutes", 20)
                for dish in allowed_dishes
            ),
            default=20,
        )

        restaurant["delivery_eta_minutes"] = calculate_delivery_eta(
            prep_minutes,
            distance,
        )

        nearby_restaurants.append(restaurant)

    # Nearest restaurant first.
    nearby_restaurants.sort(
        key=lambda restaurant: restaurant["distance_km"]
    )

    return {
        "total": len(nearby_restaurants),
        "radius_km": radius_km,
        "restaurants": nearby_restaurants,
    }


@router.get("/{restaurant_id}")
def get_restaurant(
    restaurant_id: str,
    current_user: dict = Depends(get_current_user),
):
    restaurant = restaurants_collection.find_one(
        {"id": restaurant_id},
        {"_id": 0},
    )

    if not restaurant:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found",
        )

    return restaurant
