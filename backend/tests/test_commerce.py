
def test_restaurant_search(commerce_client):
    client = commerce_client["client"]

    response = client.get(
        "/api/restaurants/",
        params={"city": "Pune", "cuisine": "Italian"}
    )

    assert response.status_code == 200
    assert response.json()["total"] >= 1


def test_menu(commerce_client):
    client = commerce_client["client"]
    restaurant_id = commerce_client["restaurant_id"]

    response = client.get(f"/api/menus/{restaurant_id}")

    assert response.status_code == 200
    assert response.json()["available_dishes"] == 1


def test_complete_order_flow(commerce_client):
    client = commerce_client["client"]
    dish_id = commerce_client["dish_id"]

    # Add dish to cart.
    response = client.post(
        "/api/cart/items",
        json={"dish_id": dish_id, "quantity": 2}
    )

    assert response.status_code == 200
    assert response.json()["subtotal"] == 400

    # Preview order.
    response = client.post(
        "/api/orders/preview",
        json={}
    )

    assert response.status_code == 200

    confirmation_id = response.json()["confirmation_id"]

    # Place order.
    response = client.post(
        "/api/orders/place",
        json={"confirmation_id": confirmation_id}
    )

    assert response.status_code == 200

    order_id = response.json()["order_id"]

    # Track order.
    response = client.get(
        f"/api/orders/{order_id}/track"
    )

    assert response.status_code == 200
    assert response.json()["status"] == "PLACED"

    # Advance through lifecycle.
    expected_statuses = [
        "ACCEPTED",
        "PREPARING",
        "OUT_FOR_DELIVERY",
        "DELIVERED"
    ]

    for expected in expected_statuses:
        response = client.post(
            f"/api/orders/{order_id}/simulate"
        )

        assert response.status_code == 200
        assert response.json()["current_status"] == expected

    # Delivered order cannot be advanced again.
    response = client.post(
        f"/api/orders/{order_id}/simulate"
    )

    assert response.status_code == 400


def test_invalid_confirmation(commerce_client):
    client = commerce_client["client"]

    response = client.post(
        "/api/orders/place",
        json={"confirmation_id": "invalid-confirmation"}
    )

    assert response.status_code == 404


def test_closed_restaurant_rejects_cart(commerce_client):
    from app.database.connection import db

    restaurant_id = commerce_client["restaurant_id"]
    client = commerce_client["client"]
    dish_id = commerce_client["dish_id"]

    db["restaurants"].update_one(
        {"id": restaurant_id},
        {"$set": {"is_open": False}}
    )

    response = client.post(
        "/api/cart/items",
        json={"dish_id": dish_id, "quantity": 1}
    )

    assert response.status_code == 400
