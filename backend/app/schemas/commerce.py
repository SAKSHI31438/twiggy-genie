
from typing import Literal
from pydantic import BaseModel, Field, model_validator


VegType = Literal["veg", "egg", "nonveg"]


class AddCartItemRequest(BaseModel):
    dish_id: str = Field(min_length=1)
    quantity: int = Field(default=1, ge=1, le=20)


class UpdateCartItemRequest(BaseModel):
    quantity: int = Field(ge=1, le=20)


class PreviewOrderRequest(BaseModel):
    delivery_address_id: str | None = None
    delivery_lat: float | None = None
    delivery_lng: float | None = None

    @model_validator(mode="after")
    def validate_coordinates(self):
        if (self.delivery_lat is None) != (self.delivery_lng is None):
            raise ValueError(
                "Both delivery_lat and delivery_lng must be provided together"
            )
        return self


class PlaceOrderRequest(BaseModel):
    confirmation_id: str = Field(min_length=1)


class CancelOrderRequest(BaseModel):
    reason: str = Field(default="Customer requested cancellation", max_length=250)


class RestaurantSearchFilters(BaseModel):
    city: str | None = None
    cuisine: str | None = None
    name: str | None = None
    veg_type: VegType | None = None
    min_rating: float | None = Field(default=None, ge=0, le=5)
    min_price: float | None = Field(default=None, ge=0)
    max_price: float | None = Field(default=None, ge=0)
    min_price_band: int | None = Field(default=None, ge=1, le=4)
    max_price_band: int | None = Field(default=None, ge=1, le=4)

    @model_validator(mode="after")
    def validate_ranges(self):
        if self.min_price is not None and self.max_price is not None:
            if self.min_price > self.max_price:
                raise ValueError("min_price cannot exceed max_price")

        if self.min_price_band is not None and self.max_price_band is not None:
            if self.min_price_band > self.max_price_band:
                raise ValueError("Invalid price band range")

        return self
