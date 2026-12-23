from sqlite3 import Connection

from database import queries
from database.connection import get_connection
from models.inventory_transaction import InventoryTransaction, TransactionType
from models.product import Product
from utils.exceptions import InsufficientStockError, ProductNotFoundError

INCREASE_TYPES = (TransactionType.STOCK_IN, TransactionType.CANCEL_ORDER)


class InventoryManager:
    def change_stock(self, conn: Connection, product_id: int, quantity: int,
                     transaction_type: TransactionType, description: str = "") -> Product:
        transaction = InventoryTransaction(product_id, transaction_type, quantity, description)
        row = queries.select_product(conn, product_id)
        if row is None:
            raise ProductNotFoundError(f"Product {product_id} not found")
        product = Product.from_row(row)

        if transaction_type in INCREASE_TYPES:
            product.quantity += quantity
        elif quantity > product.quantity:
            raise InsufficientStockError(
                f"Not enough stock for {product.name}: only {product.quantity} left")
        else:
            product.quantity -= quantity

        queries.update_quantity(conn, product_id, product.quantity)
        queries.insert_transaction(conn, transaction)
        return product

    def add_stock(self, product_id: int, quantity: int, description: str = "") -> Product:
        with get_connection() as conn:
            return self.change_stock(conn, product_id, quantity,
                                     TransactionType.STOCK_IN, description)

    def remove_stock(self, product_id: int, quantity: int, description: str = "") -> Product:
        with get_connection() as conn:
            return self.change_stock(conn, product_id, quantity,
                                     TransactionType.STOCK_OUT, description)

    def out_of_stock(self) -> list[Product]:
        with get_connection() as conn:
            rows = queries.select_out_of_stock(conn)
        return [Product.from_row(row) for row in rows]

    def history(self, product_id: int | None = None) -> list[InventoryTransaction]:
        with get_connection() as conn:
            rows = queries.select_transactions(conn, product_id)
        return [InventoryTransaction.from_row(row) for row in rows]