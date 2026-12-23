
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class RestaurantItem(BaseModel):
    id: str
    name: str
    city: str
    cuisine: str
    rating: float
    price_band: int
    available_dish_count: int
    distance_km: float | None = None
    delivery_eta_minutes: int | None = None


class RestaurantSearchOutput(BaseModel):
    total: int
    restaurants: list[RestaurantItem]


class DishItem(BaseModel):
    id: str
    restaurant_id: str
    name: str
    veg_type: Literal["veg", "egg", "nonveg"]
    jain_friendly: bool
    spice_level: int
    allergens: list[str]
    price: float
    prep_minutes: int
    rating: float


class MenuOutput(BaseModel):
    restaurant_id: str
    restaurant_name: str
    is_open: bool
    total_dishes: int
    available_dishes: int
    dishes: list[DishItem]


class CartItemOutput(BaseModel):
    dish_id: str
    restaurant_id: str
    name: str
    price: float
    quantity: int


class CartOutput(BaseModel):
    user_id: str
    items: list[CartItemOutput]
    subtotal: float
    delivery_fee: float
    tax: float
    total: float


class PreviewOrderOutput(BaseModel):
    confirmation_id: str
    expires_at: datetime
    restaurant: str
    items: list[CartItemOutput]
    subtotal: float
    delivery_fee: float
    tax: float
    total: float
    distance_km: float | None = None
    eta_minutes: int | None = None
    message: str
    requires_additional_confirmation: bool = False


class PlaceOrderOutput(BaseModel):
    message: str
    order_id: str
    status: Literal["PLACED"]
    total: float


class StatusHistoryItem(BaseModel):
    status: str
    timestamp: datetime


class TrackOrderOutput(BaseModel):
    order_id: str
    status: str
    restaurant_name: str
    total: float
    eta_minutes: int | None = None
    status_history: list[StatusHistoryItem]


class CancelOrderOutput(BaseModel):
    message: str
    order_id: str
    status: Literal["CANCELLED"]
