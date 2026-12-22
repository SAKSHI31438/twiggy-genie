
from app.database.connection import db


def create_commerce_indexes():
    db["carts"].create_index(
        "user_id",
        unique=True
    )

    db["orders"].create_index(
        "order_id",
        unique=True
    )

    db["orders"].create_index("user_id")
    db["orders"].create_index("status")

    db["confirmations"].create_index(
        "confirmation_id",
        unique=True
    )

    db["confirmations"].create_index("user_id")
    db["confirmations"].create_index("expires_at")


def create_dataset_indexes():
    db["restaurants"].create_index(
        "id",
        unique=True
    )

    db["restaurants"].create_index("city")
    db["restaurants"].create_index("cuisine")
    db["restaurants"].create_index("is_open")

    db["dishes"].create_index(
        "id",
        unique=True
    )

    db["dishes"].create_index("restaurant_id")
    db["dishes"].create_index("veg_type")
    db["dishes"].create_index("jain_friendly")
