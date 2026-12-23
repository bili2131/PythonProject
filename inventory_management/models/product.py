from datetime import datetime


class Product:
    def __init__(self, name: str, description: str, category: str,
                 price: float, quantity: int, minimum_stock: int,
                 id: int | None = None, created_at: str | None = None) -> None:
        self.id = id
        self.name = name
        self.description = description
        self.category = category
        self.price = price
        self.quantity = quantity
        self.minimum_stock = minimum_stock
        self.created_at = created_at or datetime.now().isoformat()

    @staticmethod
    def _check_not_negative(value: float, field: str) -> None:
        if value < 0:
            raise ValueError(f"{field} cannot be negative")

    @property
    def price(self) -> float:
        return self._price

    @price.setter
    def price(self, value: float) -> None:
        self._check_not_negative(value, "Price")
        self._price = value

    @property
    def quantity(self) -> int:
        return self._quantity

    @quantity.setter
    def quantity(self, value: int) -> None:
        self._check_not_negative(value, "Quantity")
        self._quantity = value

    @classmethod
    def from_row(cls, row) -> "Product":
        return cls(**dict(row))

    def is_low_stock(self) -> bool:
        return self.quantity < self.minimum_stock

    def __str__(self) -> str:
        return f"{self.name} | price: {self.price} | quantity: {self.quantity}"