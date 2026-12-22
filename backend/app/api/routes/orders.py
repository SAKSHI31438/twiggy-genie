
from fastapi import APIRouter, Depends
from app.auth.dependencies import get_current_user
from app.schemas.commerce import (
    PreviewOrderRequest,
    PlaceOrderRequest,
    CancelOrderRequest
)
from app.services.order_service import (
    preview_order,
    place_order,
    cancel_order,
    track_order,
    simulate_order_status
)
from fastapi import APIRouter, Depends, HTTPException
from app.auth.dependencies import get_current_user
from app.database.connection import db

router = APIRouter()


@router.post("/preview")
def preview(
    data: PreviewOrderRequest,
    current_user: dict = Depends(get_current_user)
):
    return preview_order(
        current_user,
        data.delivery_lat,
        data.delivery_lng
    )


@router.post("/place")
def place(
    data: PlaceOrderRequest,
    current_user: dict = Depends(get_current_user)
):
    return place_order(
        current_user,
        data.confirmation_id
    )


@router.get("/{order_id}/track")
def track(
    order_id: str,
    current_user: dict = Depends(get_current_user)
):
    return track_order(current_user["id"], order_id)


@router.post("/{order_id}/cancel")
def cancel(
    order_id: str,
    data: CancelOrderRequest,
    current_user: dict = Depends(get_current_user)
):
    return cancel_order(
        current_user["id"],
        order_id,
        data.reason
    )


@router.post("/{order_id}/simulate")
def simulate(
    order_id: str,
    current_user: dict = Depends(get_current_user)
):
    return simulate_order_status(
        current_user["id"],
        order_id
    )
@router.get("/")
def get_my_orders(user=Depends(get_current_user)):
    orders = list(
        db.orders.find(
            {"user_id": user["id"]}
        ).sort("created_at", -1)
    )

    result = []

    for order in orders:
        order.pop("_id", None)
        result.append(order)

    return {
        "orders": result,
        "total_orders": len(result)
    }
