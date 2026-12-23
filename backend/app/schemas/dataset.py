
from pydantic import BaseModel, ConfigDict, Field


class RestaurantSchema(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    name: str
    city: str
    cuisine: str
    description: str
    lat: float
    lng: float
    rating: float
    open_hours: str
    is_open: bool
    price_band: int = Field(ge=1, le=4)


class DishSchema(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    restaurant_id: str
    name: str
    veg_type: Literal["veg", "egg", "nonveg"]
    jain_friendly: bool
    spice_level: int = Field(ge=0, le=5)
    allergens: list[str]
    price: float
    prep_minutes: int
    rating: float
    is_available: bool = True
