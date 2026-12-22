
import os
from uuid import uuid4

# Set before importing the FastAPI application.
os.environ["DATABASE_NAME"] = "twiggy_genie_test"

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.database.connection import db
from app.auth.security import create_access_token


@pytest.fixture
def commerce_client():
    user_id = str(uuid4())
    restaurant_id = "TEST-R-" + uuid4().hex[:8]
    dish_id = "TEST-D-" + uuid4().hex[:8]

    user = {
        "id": user_id,
        "name": "Commerce Test User",
        "email": f"{user_id}@test.local",
        "diet": "veg",
        "allergens": [],
        "city": "Pune",
        "budget": 1000,
        "addresses": []
    }

    restaurant = {
        "id": restaurant_id,
        "name": "Test Restaurant",
        "city": "Pune",
        "cuisine": "Italian",
        "description": "Test restaurant",
        "lat": 18.5204,
        "lng": 73.8567,
        "rating": 4.5,
        "open_hours": "10:00-23:00",
        "is_open": True,
        "price_band": 2
    }

    dish = {
        "id": dish_id,
        "restaurant_id": restaurant_id,
        "name": "Test Veg Pizza",
        "veg_type": "veg",
        "jain_friendly": True,
        "spice_level": 1,
        "allergens": [],
        "price": 200,
        "prep_minutes": 20,
        "rating": 4.5
    }

    db["users"].insert_one(user)
    db["restaurants"].insert_one(restaurant)
    db["dishes"].insert_one(dish)

    token = create_access_token(user_id)

    client = TestClient(app)
    client.headers.update({
        "Authorization": f"Bearer {token}"
    })

    yield {
        "client": client,
        "user_id": user_id,
        "restaurant_id": restaurant_id,
        "dish_id": dish_id
    }

    client.close()

    db["users"].delete_one({"id": user_id})
    db["restaurants"].delete_one({"id": restaurant_id})
    db["dishes"].delete_one({"id": dish_id})
    db["carts"].delete_one({"user_id": user_id})
    db["orders"].delete_many({"user_id": user_id})
    db["confirmations"].delete_many({"user_id": user_id})
