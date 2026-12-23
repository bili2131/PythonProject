from sqlite3 import Connection, Row

from database import queries
from database.connection import get_connection
from models.inventory_transaction import TransactionType
from models.order import Order, OrderStatus
from models.order_item import OrderItem
from services.inventory_service import InventoryManager
from utils.exceptions import CustomerNotFoundError, OrderNotFoundError, ProductNotFoundError
from utils.logger import log_time


class OrderManager:
    def __init__(self) -> None:
        self._inventory = InventoryManager()

    @log_time
    def create(self, customer_id: int, requested: list[tuple[int, int]]) -> Order:
        with get_connection() as conn:
            if queries.select_customer(conn, customer_id) is None:
                raise CustomerNotFoundError(f"Customer {customer_id} not found")
            items = [self._build_item(conn, product_id, quantity)
                     for product_id, quantity in requested]
            order = Order(customer_id, items)
            order.id = queries.insert_order(conn, order)
            for item in items:
                queries.insert_order_item(conn, order.id, item)
                self._inventory.change_stock(conn, item.product_id, item.quantity,
                                             TransactionType.ORDER, f"Order {order.id}")
        return order

    def get(self, order_id: int) -> Order:
        with get_connection() as conn:
            return self._load(conn, order_id)

    def search(self, customer_id: int | None = None, status: str | None = None,
               date: str | None = None) -> list[Order]:
        with get_connection() as conn:
            rows = queries.search_orders(conn, customer_id, status, date)
            return [self._from_row(conn, row) for row in rows]

    @log_time
    def update_status(self, order_id: int, new_status: OrderStatus) -> Order:
        with get_connection() as conn:
            order = self._load(conn, order_id)
            order.change_status(new_status)
            queries.update_order_status(conn, order_id, new_status.value)
            if new_status == OrderStatus.CANCELLED:
                for item in order.items:
                    self._inventory.change_stock(conn, item.product_id, item.quantity,
                                                 TransactionType.CANCEL_ORDER,
                                                 f"Cancelled order {order_id}")
        return order

    def cancel(self, order_id: int) -> Order:
        return self.update_status(order_id, OrderStatus.CANCELLED)

    @staticmethod
    def _build_item(conn: Connection, product_id: int, quantity: int) -> OrderItem:
        product = queries.select_product(conn, product_id)
        if product is None:
            raise ProductNotFoundError(f"Product {product_id} not found")
        return OrderItem(product_id, product["name"], quantity, product["price"])

    @staticmethod
    def _from_row(conn: Connection, row: Row) -> Order:
        items = [OrderItem.from_row(r) for r in queries.select_order_items(conn, row["id"])]
        return Order.from_row(row, items)

    def _load(self, conn: Connection, order_id: int) -> Order:
        row = queries.select_order(conn, order_id)
        if row is None:
            raise OrderNotFoundError(f"Order {order_id} not found")
        return self._from_row(conn, row)