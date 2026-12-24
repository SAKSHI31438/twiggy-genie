from typing import Literal

from app.database.connection import db
from app.schemas.commerce import RestaurantSearchFilters

from app.services.restaurant_service import (
    search_restaurants as service_search_restaurants,
    calculate_distance,
    calculate_delivery_eta,
    is_dish_allowed,
)

from app.services.cart_service import (
    add_item,
    remove_item,
    calculate_cart,
)

from app.services.order_service import (
    preview_order as service_preview_order,
    place_order as service_place_order,
    track_order as service_track_order,
    cancel_order as service_cancel_order,
)

from app.mcp_server.context import get_mcp_user

from app.mcp_server.schemas import (
    RestaurantSearchOutput,
    RestaurantItem,
    MenuOutput,
    DishItem,
    CartOutput,
    PreviewOrderOutput,
    PlaceOrderOutput,
    TrackOrderOutput,
    CancelOrderOutput,
)


restaurants_collection = db["restaurants"]
dishes_collection = db["dishes"]


def register_tools(mcp):

    @mcp.tool()
    def search_restaurants(
        city: str | None = None,
        cuisine: str | None = None,
        name: str | None = None,
        veg_type: Literal["veg", "egg", "nonveg"] | None = None,
        min_rating: float | None = None,
        min_price: float | None = None,
        max_price: float | None = None,
        min_price_band: int | None = None,
        max_price_band: int | None = None,
        user_lat: float | None = None,
        user_lng: float | None = None,
    ) -> RestaurantSearchOutput:
        """Search open restaurants that have dishes compatible with the user."""

        user = get_mcp_user()

        if (user_lat is None) != (user_lng is None):
            raise ValueError(
                "Provide both user_lat and user_lng together"
            )

        city = city or user.get("city")

        filters = RestaurantSearchFilters(
            city=city,
            cuisine=cuisine,
            name=name,
            veg_type=veg_type,
            min_rating=min_rating,
            min_price=min_price,
            max_price=max_price,
            min_price_band=min_price_band,
            max_price_band=max_price_band,
        )

        restaurants = service_search_restaurants(
            filters,
            user,
        )

        output = []

        for restaurant in restaurants:
            distance = None
            eta = None

            if user_lat is not None:
                distance = calculate_distance(
                    user_lat,
                    user_lng,
                    restaurant["lat"],
                    restaurant["lng"],
                )

                compatible_dishes = list(
                    dishes_collection.find(
                        {"restaurant_id": restaurant["id"]},
                        {"_id": 0},
                    )
                )

                compatible_dishes = [
                    dish
                    for dish in compatible_dishes
                    if is_dish_allowed(
                        dish,
                        user.get("diet", "veg"),
                        user.get("allergens", []),
                    )
                ]

                prep_time = min(
                    (
                        dish.get("prep_minutes", 20)
                        for dish in compatible_dishes
                    ),
                    default=20,
                )

                eta = calculate_delivery_eta(
                    prep_time,
                    distance,
                )

            output.append(
                RestaurantItem(
                    id=restaurant["id"],
                    name=restaurant["name"],
                    city=restaurant["city"],
                    cuisine=restaurant["cuisine"],
                    rating=restaurant["rating"],
                    price_band=restaurant["price_band"],
                    available_dish_count=restaurant["available_dish_count"],
                    distance_km=(
                        round(distance, 2)
                        if distance is not None
                        else None
                    ),
                    delivery_eta_minutes=eta,
                )
            )

        return RestaurantSearchOutput(
            total=len(output),
            restaurants=output,
        )

    @mcp.tool()
    def get_menu(
        restaurant_id: str,
        max_dish_price: float | None = None,
    ) -> MenuOutput:
        """Return only available dishes compatible with the user's restrictions."""

        user = get_mcp_user()

        restaurant = restaurants_collection.find_one(
            {"id": restaurant_id},
            {"_id": 0},
        )

        if not restaurant:
            raise ValueError("Restaurant not found")

        if not restaurant.get("is_open", False):
            raise ValueError("Restaurant is currently closed")

        dishes = list(
            dishes_collection.find(
                {"restaurant_id": restaurant_id},
                {"_id": 0},
            )
        )

        allowed = [
            dish
            for dish in dishes
            if is_dish_allowed(
                dish,
                user.get("diet", "veg"),
                user.get("allergens", []),
            )
        ]

        if max_dish_price is not None:
            allowed = [
                dish
                for dish in allowed
                if float(dish.get("price", 0)) <= max_dish_price
            ]

        return MenuOutput(
            restaurant_id=restaurant_id,
            restaurant_name=restaurant["name"],
            is_open=restaurant.get("is_open", False),
            total_dishes=len(dishes),
            available_dishes=len(allowed),
            dishes=[
                DishItem(
                    id=dish["id"],
                    restaurant_id=dish["restaurant_id"],
                    name=dish["name"],
                    veg_type=dish.get("veg_type", ""),
                    jain_friendly=bool(dish.get("jain_friendly", False)),
                    spice_level=dish.get("spice_level", 0),
                    allergens=dish.get("allergens", []),
                    price=float(dish.get("price", 0)),
                    prep_minutes=dish.get("prep_minutes", 20),
                    rating=dish.get("rating", 0),
                )
                for dish in allowed
            ],
        )

    @mcp.tool()
    def add_to_cart(
        dish_id: str,
        quantity: int = 1,
    ) -> CartOutput:
        """Add a compatible dish to the authenticated user's cart."""

        user = get_mcp_user()

        result = add_item(
            user,
            dish_id,
            quantity,
        )

        return CartOutput.model_validate(result)

    @mcp.tool()
    def remove_from_cart(
        dish_id: str,
    ) -> CartOutput:
        """Remove a dish from the authenticated user's cart."""

        user = get_mcp_user()

        # remove_item expects the user's ID, not the full user dictionary.
        result = remove_item(
            user["id"],
            dish_id,
        )

        return CartOutput.model_validate(result)

    @mcp.tool()
    def view_cart() -> CartOutput:
        """View the authenticated user's cart and calculated totals."""

        user = get_mcp_user()

        result = calculate_cart(user["id"])

        return CartOutput.model_validate(result)

    @mcp.tool()
    def preview_order(
        delivery_lat: float | None = None,
        delivery_lng: float | None = None,
    ) -> PreviewOrderOutput:
        """Preview the cart and generate a user-bound confirmation ID."""

        user = get_mcp_user()

        if (delivery_lat is None) != (delivery_lng is None):
            raise ValueError(
                "Both delivery coordinates must be provided together"
            )

        result = service_preview_order(
            user,
            delivery_lat,
            delivery_lng,
        )

        return PreviewOrderOutput.model_validate(result)

    @mcp.tool()
    def place_order(
        confirmation_id: str,
        high_value_confirmed: bool = False,
    ) -> PlaceOrderOutput:
        """
        Place an order using a valid confirmation ID.
        The backend independently enforces high-value confirmation.
        """

        user = get_mcp_user()

        result = service_place_order(
            user,
            confirmation_id,
            high_value_confirmed=high_value_confirmed,
        )

        return PlaceOrderOutput.model_validate(result)

    @mcp.tool()
    def track_order(
        order_id: str,
    ) -> TrackOrderOutput:
        """Track an order belonging to the authenticated user."""

        user = get_mcp_user()

        result = service_track_order(
            user["id"],
            order_id,
        )

        return TrackOrderOutput.model_validate(result)

    @mcp.tool()
    def cancel_order(
        order_id: str,
        reason: str = "Customer requested cancellation",
    ) -> CancelOrderOutput:
        """Cancel an eligible order belonging to the authenticated user."""

        user = get_mcp_user()

        result = service_cancel_order(
            user["id"],
            order_id,
            reason,
        )

        return CancelOrderOutput.model_validate(result)