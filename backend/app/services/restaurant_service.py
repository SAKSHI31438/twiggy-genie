from math import radians, sin, cos, sqrt, atan2

from app.database.connection import db

restaurants_collection = db["restaurants"]
dishes_collection = db["dishes"]


def calculate_distance(lat1, lng1, lat2, lng2):
    """Calculate geographical distance in kilometres using Haversine."""
    earth_radius = 6371

    lat1, lng1, lat2, lng2 = map(
        radians, [lat1, lng1, lat2, lng2]
    )

    dlat = lat2 - lat1
    dlng = lng2 - lng1

    a = (
        sin(dlat / 2) ** 2
        + cos(lat1) * cos(lat2) * sin(dlng / 2) ** 2
    )

    c = 2 * atan2(sqrt(a), sqrt(1 - a))
    return earth_radius * c


def is_dish_available(dish):
    """Missing availability field is treated as available for legacy data."""
    return dish.get("is_available", True) is True


def is_dish_allowed(dish, diet, allergens):
    """Validate availability, allergens and dietary restrictions."""

    if not is_dish_available(dish):
        return False

    veg_type = str(dish.get("veg_type", "")).lower()

    user_allergens = {
        str(item).strip().lower()
        for item in (allergens or [])
    }

    dish_allergens = {
        str(item).strip().lower()
        for item in (dish.get("allergens") or [])
    }

    if user_allergens.intersection(dish_allergens):
        return False

    diet = str(diet or "veg").lower()

    if diet == "veg":
        return veg_type == "veg"

    if diet == "jain":
        return (
            veg_type == "veg"
            and dish.get("jain_friendly") is True
        )

    if diet == "eggetarian":
        return veg_type in ["veg", "egg"]

    if diet == "nonveg":
        return veg_type in ["veg", "egg", "nonveg"]

    return False


def calculate_delivery_eta(prep_minutes, distance_km):
    """Estimate preparation plus travel time."""
    travel_minutes = (distance_km / 20) * 60
    return round(prep_minutes + travel_minutes)


def search_restaurants(filters, user):
    query = {"is_open": True}

    if filters.city:
        query["city"] = {
            "$regex": f"^{filters.city.strip()}$",
            "$options": "i"
        }

    if filters.name:
        query["name"] = {
            "$regex": filters.name.strip(),
            "$options": "i"
        }

    if filters.cuisine:
        query["cuisine"] = {
            "$regex": filters.cuisine.strip(),
            "$options": "i"
        }

    if filters.min_rating is not None:
        query["rating"] = {"$gte": filters.min_rating}

    if (
        filters.min_price_band is not None
        or filters.max_price_band is not None
    ):
        query["price_band"] = {}

        if filters.min_price_band is not None:
            query["price_band"]["$gte"] = filters.min_price_band

        if filters.max_price_band is not None:
            query["price_band"]["$lte"] = filters.max_price_band

    restaurants = list(
        restaurants_collection.find(query, {"_id": 0})
    )

    results = []

    for restaurant in restaurants:
        dish_query = {
            "restaurant_id": restaurant["id"]
        }

        if filters.min_price is not None or filters.max_price is not None:
            dish_query["price"] = {}

            if filters.min_price is not None:
                dish_query["price"]["$gte"] = filters.min_price

            if filters.max_price is not None:
                dish_query["price"]["$lte"] = filters.max_price

        candidate_dishes = list(
            dishes_collection.find(dish_query, {"_id": 0})
        )

        allowed_dishes = [
            dish for dish in candidate_dishes
            if is_dish_allowed(
                dish,
                user.get("diet", "veg"),
                user.get("allergens", [])
            )
        ]

        if not allowed_dishes:
            continue

        if filters.veg_type:
            if not any(
                dish.get("veg_type") == filters.veg_type
                for dish in allowed_dishes
            ):
                continue

        restaurant["available_dish_count"] = len(allowed_dishes)
        restaurant["delivery_eta_minutes"] = None
        restaurant["distance_km"] = None

        results.append(restaurant)

    return results