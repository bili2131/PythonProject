class OrderItem:
    def __init__(self, product_id: int, product_name: str,
                 quantity: int, unit_price: float) -> None:
        if quantity <= 0:
            raise ValueError("Quantity must be greater than 0")
        self.product_id = product_id
        self.product_name = product_name
        self.quantity = quantity
        self.unit_price = unit_price

    @property
    def subtotal(self) -> float:
        return round(self.quantity * self.unit_price, 2)

    @classmethod
    def from_row(cls, row) -> "OrderItem":
        return cls(row["product_id"], row["product_name"],
                   row["quantity"], row["unit_price"])

    def __str__(self) -> str:
        return f"{self.product_name} x {self.quantity} = {self.subtotal}"