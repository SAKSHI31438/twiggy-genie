import re
from math import radians, sin, cos, sqrt, atan2

from app.database.connection import db


restaurants_collection = db["restaurants"]
dishes_collection = db["dishes"]


def _normalise_bool(value, default=False):
    """Safely normalize boolean values coming from MongoDB."""
    if value is None:
        return default

    if isinstance(value, bool):
        return value

    if isinstance(value, (int, float)):
        return value == 1

    if isinstance(value, str):
        return value.strip().lower() in {"true", "1", "yes"}

    return False


def is_dish_available(dish):
    """
    Missing availability means legacy dish data is available.
    Explicit false-like values mean unavailable.
    """
    return _normalise_bool(
        dish.get("is_available"),
        default=True,
    )


def is_dish_allowed(dish, diet, allergens):
    """Check availability, allergens and dietary restrictions."""

    if not is_dish_available(dish):
        return False

    veg_type = str(dish.get("veg_type", "")).strip().lower()

    user_allergens = {
        str(item).strip().lower()
        for item in (allergens or [])
        if str(item).strip()
    }

    dish_allergens = {
        str(item).strip().lower()
        for item in (dish.get("allergens") or [])
        if str(item).strip()
    }

    if user_allergens.intersection(dish_allergens):
        return False

    diet = str(diet or "veg").strip().lower()

    if diet == "veg":
        return veg_type == "veg"

    if diet == "jain":
        # Missing or false Jain flag must never be treated as Jain-friendly.
        return (
            veg_type == "veg"
            and _normalise_bool(
                dish.get("jain_friendly"),
                default=False,
            )
        )

    if diet == "eggetarian":
        return veg_type in {"veg", "egg"}

    if diet == "nonveg":
        return veg_type in {"veg", "egg", "nonveg"}

    return False


def calculate_distance(lat1, lng1, lat2, lng2):
    """Calculate geographical distance in kilometres using Haversine."""
    earth_radius = 6371

    lat1, lng1, lat2, lng2 = map(
        radians,
        [lat1, lng1, lat2, lng2],
    )

    dlat = lat2 - lat1
    dlng = lng2 - lng1

    a = (
        sin(dlat / 2) ** 2
        + cos(lat1) * cos(lat2) * sin(dlng / 2) ** 2
    )

    c = 2 * atan2(sqrt(a), sqrt(1 - a))
    return earth_radius * c


def calculate_delivery_eta(prep_minutes, distance_km):
    """Estimate preparation plus travel time."""
    travel_minutes = (distance_km / 20) * 60
    return round(prep_minutes + travel_minutes)


def _add_regex_filter(query, field, value, exact=False):
    if not value:
        return

    pattern = re.escape(str(value).strip())

    if exact:
        pattern = f"^{pattern}$"

    query[field] = {
        "$regex": pattern,
        "$options": "i",
    }


def search_restaurants(filters, user):
    """Search open restaurants that have at least one compatible dish."""

    query = {"is_open": True}

    _add_regex_filter(query, "city", filters.city, exact=True)
    _add_regex_filter(query, "name", filters.name)
    _add_regex_filter(query, "cuisine", filters.cuisine)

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

    user_diet = user.get("diet", "veg")
    user_allergens = user.get("allergens", [])

    for restaurant in restaurants:
        dish_query = {
            "restaurant_id": restaurant["id"],
        }

        if (
            filters.min_price is not None
            or filters.max_price is not None
        ):
            dish_query["price"] = {}

            if filters.min_price is not None:
                dish_query["price"]["$gte"] = filters.min_price

            if filters.max_price is not None:
                dish_query["price"]["$lte"] = filters.max_price

        candidate_dishes = list(
            dishes_collection.find(dish_query, {"_id": 0})
        )

        allowed_dishes = [
            dish
            for dish in candidate_dishes
            if is_dish_allowed(
                dish,
                user_diet,
                user_allergens,
            )
        ]

        if filters.veg_type:
            requested_veg_type = str(filters.veg_type).strip().lower()

            allowed_dishes = [
                dish
                for dish in allowed_dishes
                if str(dish.get("veg_type", "")).strip().lower()
                == requested_veg_type
            ]

        if not allowed_dishes:
            continue

        restaurant["available_dish_count"] = len(allowed_dishes)
        restaurant["delivery_eta_minutes"] = None
        restaurant["distance_km"] = None

        results.append(restaurant)

    return results