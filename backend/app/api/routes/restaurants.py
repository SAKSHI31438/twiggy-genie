
from fastapi import APIRouter, Depends, Query

from app.auth.dependencies import get_current_user
from app.database.connection import db
from app.schemas.commerce import RestaurantSearchFilters
from app.services.restaurant_service import search_restaurants

router = APIRouter()

restaurants_collection = db["restaurants"]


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
    current_user: dict = Depends(get_current_user),
):
    # Always use the city saved in the authenticated user's profile.
    profile_city = (
        current_user.get("city") or ""
    ).strip()

    # Do not allow a query parameter to override the profile city.
    selected_city = profile_city

    filters = RestaurantSearchFilters(
        name=name,
        city=selected_city,
        cuisine=cuisine,
        veg_type=veg_type,
        min_rating=min_rating,
        min_price=min_price,
        max_price=max_price,
        min_price_band=min_price_band,
        max_price_band=max_price_band,
    )

    restaurants = search_restaurants(filters, current_user)

    return {
        "total": len(restaurants),
        "city": selected_city,
        "restaurants": restaurants,
    }


@router.get("/{restaurant_id}")
def get_restaurant(
    restaurant_id: str,
    current_user: dict = Depends(get_current_user),
):
    restaurant = restaurants_collection.find_one(
        {
            "id": restaurant_id,
            "city": current_user.get("city"),
        },
        {"_id": 0},
    )

    if not restaurant:
        from fastapi import HTTPException

        raise HTTPException(
            status_code=404,
            detail="Restaurant not found",
        )

    return restaurant
