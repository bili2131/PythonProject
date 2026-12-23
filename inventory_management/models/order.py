from datetime import datetime
from enum import Enum

from models.order_item import OrderItem
from utils.exceptions import InvalidOrderStatusError


class OrderStatus(str, Enum):
    PENDING = "PENDING"
    CONFIRMED = "CONFIRMED"
    SHIPPED = "SHIPPED"
    DELIVERED = "DELIVERED"
    CANCELLED = "CANCELLED"


ALLOWED_CHANGES = {
    OrderStatus.PENDING: [OrderStatus.CONFIRMED, OrderStatus.CANCELLED],
    OrderStatus.CONFIRMED: [OrderStatus.SHIPPED, OrderStatus.CANCELLED],
    OrderStatus.SHIPPED: [OrderStatus.DELIVERED, OrderStatus.CANCELLED],
    OrderStatus.DELIVERED: [],
    OrderStatus.CANCELLED: [],
}


class Order:
    def __init__(self, customer_id: int, items: list[OrderItem],
                 status: OrderStatus = OrderStatus.PENDING,
                 id: int | None = None, created_at: str | None = None) -> None:
        if not items:
            raise ValueError("Order must have at least one item")
        self.id = id
        self.customer_id = customer_id
        self.items = items
        self._status = OrderStatus(status)
        self.created_at = created_at or datetime.now().isoformat()

    @property
    def status(self) -> OrderStatus:
        return self._status

    @property
    def total_price(self) -> float:
        return round(sum(item.subtotal for item in self.items), 2)

    def change_status(self, new_status: OrderStatus) -> None:
        if new_status not in ALLOWED_CHANGES[self._status]:
            raise InvalidOrderStatusError(
                f"Cannot change from {self._status.value} to {new_status.value}")
        self._status = new_status

    @classmethod
    def from_row(cls, row, items: list[OrderItem]) -> "Order":
        return cls(row["customer_id"], items, row["status"],
                   row["id"], row["created_at"])

    def __len__(self) -> int:
        return len(self.items)

    def __str__(self) -> str:
        return f"Order {self.id} | {self.status.value} | total: {self.total_price}"