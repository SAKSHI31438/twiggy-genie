
from fastapi import FastAPI
from app.database.connection import db

from app.api.routes import (
    auth,
    users,
    evaluation,
    restaurants,
    menus,
    cart,
    orders
)
from app.database.indexes import (
    create_commerce_indexes,
    create_dataset_indexes
)

app = FastAPI(
    title="Twiggy Genie API",
    description="Food ordering backend with FastAPI and MongoDB",
    version="1.0.0"
)
create_commerce_indexes()
create_dataset_indexes()

# User collection indexes
db["users"].create_index("email", unique=True)
db["users"].create_index("id", unique=True)

# Commerce collection indexes
db["carts"].create_index("user_id", unique=True)
db["orders"].create_index("order_id", unique=True)
db["orders"].create_index("user_id")
db["confirmations"].create_index("confirmation_id", unique=True)
db["confirmations"].create_index("user_id")

# Authentication and profile APIs
app.include_router(
    auth.router,
    prefix="/api/auth",
    tags=["Authentication"]
)

app.include_router(
    users.router,
    prefix="/api/users",
    tags=["User Profile"]
)

app.include_router(
    evaluation.router,
    prefix="/api/eval",
    tags=["Evaluation"]
)

# Commerce APIs
app.include_router(
    restaurants.router,
    prefix="/api/restaurants",
    tags=["Restaurants"]
)

app.include_router(
    menus.router,
    prefix="/api/menus",
    tags=["Menus"]
)

app.include_router(
    cart.router,
    prefix="/api/cart",
    tags=["Cart"]
)

app.include_router(
    orders.router,
    prefix="/api/orders",
    tags=["Orders"]
)


@app.get("/")
def root():
    return {
        "message": "Welcome to Twiggy Genie API"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }
