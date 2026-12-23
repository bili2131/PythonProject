from datetime import date

from fastapi import APIRouter

from models.order import OrderStatus
from schemas.order_schema import OrderCreate, OrderResponse, OrderStatusUpdate
from services.order_service import OrderManager

router = APIRouter(prefix="/orders", tags=["Orders"])
manager = OrderManager()


@router.get("", response_model=list[OrderResponse])
def get_orders(status: OrderStatus | None = None, order_date: date | None = None):
    return manager.search(status=status.value if status else None,
                          date=order_date.isoformat() if order_date else None)


@router.get("/{order_id}", response_model=OrderResponse)
def get_order(order_id: int):
    return manager.get(order_id)


@router.post("", response_model=OrderResponse, status_code=201)
def create_order(data: OrderCreate):
    return manager.create(data.customer_id,
                          [(item.product_id, item.quantity) for item in data.items])


@router.patch("/{order_id}/status", response_model=OrderResponse)
def update_status(order_id: int, data: OrderStatusUpdate):
    return manager.update_status(order_id, data.status)


@router.post("/{order_id}/cancel", response_model=OrderResponse)
def cancel_order(order_id: int):
    return manager.cancel(order_id)