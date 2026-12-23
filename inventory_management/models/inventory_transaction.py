from datetime import datetime
from enum import Enum


class TransactionType(str, Enum):
    STOCK_IN = "STOCK_IN"
    STOCK_OUT = "STOCK_OUT"
    ORDER = "ORDER"
    CANCEL_ORDER = "CANCEL_ORDER"


class InventoryTransaction:
    def __init__(self, product_id: int, transaction_type: TransactionType,
                 quantity: int, description: str = "",
                 id: int | None = None, created_at: str | None = None) -> None:
        if quantity <= 0:
            raise ValueError("Quantity must be greater than 0")
        self.id = id
        self.product_id = product_id
        self.transaction_type = TransactionType(transaction_type)
        self.quantity = quantity
        self.description = description
        self.created_at = created_at or datetime.now().isoformat()

    @classmethod
    def from_row(cls, row) -> "InventoryTransaction":
        return cls(**dict(row))

    def __str__(self) -> str:
        return f"{self.transaction_type.value} | product {self.product_id} | {self.quantity}"