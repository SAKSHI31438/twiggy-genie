
from typing import Literal

from pydantic import BaseModel, Field, ConfigDict, field_validator


DietType = Literal["veg", "nonveg", "jain", "eggetarian"]


class AddressSchema(BaseModel):
    label: str = "Home"
    street: str = Field(min_length=2, max_length=200)
    city: str = Field(min_length=2, max_length=100)
    state: str = Field(min_length=2, max_length=100)
    pincode: str = Field(pattern=r"^[0-9]{6}$")
    landmark: str | None = None
    is_default: bool = False


class SignupRequest(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: str
    password: str = Field(min_length=8, max_length=128)
    diet: DietType = "veg"
    allergens: list[str] = Field(default_factory=list)
    city: str = "Bengaluru"
    budget: float = Field(default=500, gt=0)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value):
        value = value.strip().lower()
        if "@" not in value or "." not in value.split("@")[-1]:
            raise ValueError("Enter a valid email address")
        return value


class LoginRequest(BaseModel):
    email: str
    password: str


class ProfileUpdateRequest(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    diet: DietType | None = None
    allergens: list[str] | None = None
    city: str | None = None
    budget: float | None = Field(default=None, gt=0)


class EvaluationTokenRequest(BaseModel):
    diet: DietType
    allergens: list[str] = Field(default_factory=list)
    city: str
    budget: float = Field(default=500, gt=0)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    model_config = ConfigDict(extra="ignore")

    id: str
    name: str
    email: str
    diet: DietType
    allergens: list[str] = Field(default_factory=list)
    city: str
    budget: float
    addresses: list[dict] = Field(default_factory=list)
