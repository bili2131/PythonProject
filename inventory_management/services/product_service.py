from database import queries
from database.connection import get_connection
from models.inventory_transaction import InventoryTransaction, TransactionType
from models.product import Product
from utils.exceptions import ConflictError, ProductNotFoundError


class ProductService:
    def add(self, product: Product) -> Product:
        with get_connection() as conn:
            product.id = queries.insert_product(conn, product)
            if product.quantity > 0:
                queries.insert_transaction(conn, InventoryTransaction(
                    product.id, TransactionType.STOCK_IN, product.quantity, "Initial stock"))
        return product

    def get(self, product_id: int) -> Product:
        with get_connection() as conn:
            row = queries.select_product(conn, product_id)
        if row is None:
            raise ProductNotFoundError(f"Product {product_id} not found")
        return Product.from_row(row)

    def search(self, name: str | None = None, category: str | None = None,
               min_price: float | None = None, max_price: float | None = None,
               sort_by: str | None = None, descending: bool = False) -> list[Product]:
        with get_connection() as conn:
            rows = queries.search_products(conn, name, category, min_price, max_price)
        products = [Product.from_row(row) for row in rows]
        if sort_by == "price":
            products.sort(key=lambda p: p.price, reverse=descending)
        elif sort_by == "quantity":
            products.sort(key=lambda p: p.quantity, reverse=descending)
        return products

    def low_stock(self) -> list[Product]:
        with get_connection() as conn:
            rows = queries.select_low_stock(conn)
        return [Product.from_row(row) for row in rows]

    def update(self, product_id: int, changes: dict) -> Product:
        product = self.get(product_id)
        for field, value in changes.items():
            setattr(product, field, value)
        with get_connection() as conn:
            queries.update_product(conn, product)
        return product

    def delete(self, product_id: int) -> None:
        self.get(product_id)
        with get_connection() as conn:
            if queries.product_has_active_orders(conn, product_id):
                raise ConflictError("Cannot delete a product with active orders")
            queries.delete_product(conn, product_id)