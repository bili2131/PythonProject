from sqlite3 import Connection, Row

from models.product import Product
from models.customer import Customer
from models.inventory_transaction import InventoryTransaction
from models.order import Order
from models.order_item import OrderItem


# ---------- Products ----------

def insert_product(conn: Connection, product: Product) -> int:
    cursor = conn.execute(
        """INSERT INTO Products
           (name, description, category, price, quantity, minimum_stock, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (product.name, product.description, product.category, product.price,
         product.quantity, product.minimum_stock, product.created_at))
    return cursor.lastrowid


def select_product(conn: Connection, product_id: int) -> Row | None:
    return conn.execute("SELECT * FROM Products WHERE id = ?", (product_id,)).fetchone()


def search_products(conn: Connection, name: str | None = None,
                    category: str | None = None, min_price: float | None = None,
                    max_price: float | None = None) -> list[Row]:
    return conn.execute(
        """SELECT * FROM Products
           WHERE (:name IS NULL OR name LIKE '%' || :name || '%')
             AND (:category IS NULL OR category = :category)
             AND (:min_price IS NULL OR price >= :min_price)
             AND (:max_price IS NULL OR price <= :max_price)
           ORDER BY id""",
        {"name": name, "category": category,
         "min_price": min_price, "max_price": max_price}).fetchall()


def select_low_stock(conn: Connection) -> list[Row]:
    return conn.execute(
        "SELECT * FROM Products WHERE quantity < minimum_stock ORDER BY quantity").fetchall()


def update_product(conn: Connection, product: Product) -> None:
    conn.execute(
        """UPDATE Products
           SET name = ?, description = ?, category = ?, price = ?, minimum_stock = ?
           WHERE id = ?""",
        (product.name, product.description, product.category,
         product.price, product.minimum_stock, product.id))


def update_quantity(conn: Connection, product_id: int, quantity: int) -> None:
    conn.execute("UPDATE Products SET quantity = ? WHERE id = ?", (quantity, product_id))


def delete_product(conn: Connection, product_id: int) -> None:
    conn.execute("DELETE FROM Products WHERE id = ?", (product_id,))


def product_has_active_orders(conn: Connection, product_id: int) -> bool:
    row = conn.execute(
        """SELECT 1 FROM OrderItems
           JOIN Orders ON Orders.id = OrderItems.order_id
           WHERE OrderItems.product_id = ?
             AND Orders.status IN ('PENDING', 'CONFIRMED', 'SHIPPED')""",
        (product_id,)).fetchone()
    return row is not None


# ---------- Customers ----------

def insert_customer(conn: Connection, customer: Customer) -> int:
    cursor = conn.execute(
        "INSERT INTO Customers (full_name, email, phone, created_at) VALUES (?, ?, ?, ?)",
        (customer.full_name, customer.email, customer.phone, customer.created_at))
    return cursor.lastrowid


def select_customer(conn: Connection, customer_id: int) -> Row | None:
    return conn.execute("SELECT * FROM Customers WHERE id = ?", (customer_id,)).fetchone()


def search_customers(conn: Connection, name: str | None = None) -> list[Row]:
    return conn.execute(
        """SELECT * FROM Customers
           WHERE (:name IS NULL OR full_name LIKE '%' || :name || '%')
           ORDER BY full_name""",
        {"name": name}).fetchall()


def update_customer(conn: Connection, customer: Customer) -> None:
    conn.execute(
        "UPDATE Customers SET full_name = ?, email = ?, phone = ? WHERE id = ?",
        (customer.full_name, customer.email, customer.phone, customer.id))


def delete_customer(conn: Connection, customer_id: int) -> None:
    conn.execute("DELETE FROM Customers WHERE id = ?", (customer_id,))


def customer_has_orders(conn: Connection, customer_id: int) -> bool:
    row = conn.execute(
        "SELECT 1 FROM Orders WHERE customer_id = ?", (customer_id,)).fetchone()
    return row is not None


# ---------- Inventory ----------

def select_out_of_stock(conn: Connection) -> list[Row]:
    return conn.execute("SELECT * FROM Products WHERE quantity = 0 ORDER BY name").fetchall()


def insert_transaction(conn: Connection, transaction: InventoryTransaction) -> None:
    conn.execute(
        """INSERT INTO InventoryTransactions
           (product_id, transaction_type, quantity, created_at, description)
           VALUES (?, ?, ?, ?, ?)""",
        (transaction.product_id, transaction.transaction_type.value,
         transaction.quantity, transaction.created_at, transaction.description))


def select_transactions(conn: Connection, product_id: int | None = None) -> list[Row]:
    return conn.execute(
        """SELECT * FROM InventoryTransactions
           WHERE (:product_id IS NULL OR product_id = :product_id)
           ORDER BY id DESC""",
        {"product_id": product_id}).fetchall()


# ---------- Orders ----------

def insert_order(conn: Connection, order: Order) -> int:
    cursor = conn.execute(
        "INSERT INTO Orders (customer_id, total_price, status, created_at) VALUES (?, ?, ?, ?)",
        (order.customer_id, order.total_price, order.status.value, order.created_at))
    return cursor.lastrowid


def insert_order_item(conn: Connection, order_id: int, item: OrderItem) -> None:
    conn.execute(
        """INSERT INTO OrderItems
           (order_id, product_id, product_name, quantity, unit_price, subtotal)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (order_id, item.product_id, item.product_name,
         item.quantity, item.unit_price, item.subtotal))


def select_order(conn: Connection, order_id: int) -> Row | None:
    return conn.execute("SELECT * FROM Orders WHERE id = ?", (order_id,)).fetchone()


def select_order_items(conn: Connection, order_id: int) -> list[Row]:
    return conn.execute(
        "SELECT * FROM OrderItems WHERE order_id = ? ORDER BY id", (order_id,)).fetchall()


def search_orders(conn: Connection, customer_id: int | None = None,
                  status: str | None = None, date: str | None = None) -> list[Row]:
    return conn.execute(
        """SELECT * FROM Orders
           WHERE (:customer_id IS NULL OR customer_id = :customer_id)
             AND (:status IS NULL OR status = :status)
             AND (:date IS NULL OR date(created_at) = :date)
           ORDER BY created_at DESC""",
        {"customer_id": customer_id, "status": status, "date": date}).fetchall()


def update_order_status(conn: Connection, order_id: int, status: str) -> None:
    conn.execute("UPDATE Orders SET status = ? WHERE id = ?", (status, order_id))



# ---------- Reports ----------

SALES_QUERY = """
SELECT Orders.id AS order_id,
       Orders.created_at,
       Orders.status,
       OrderItems.product_name,
       OrderItems.quantity,
       OrderItems.subtotal,
       COALESCE(Products.category, 'Deleted') AS category
FROM OrderItems
JOIN Orders ON Orders.id = OrderItems.order_id
LEFT JOIN Products ON Products.id = OrderItems.product_id
ORDER BY Orders.created_at
"""

ORDERS_QUERY = "SELECT * FROM Orders ORDER BY created_at"

PRODUCTS_QUERY = "SELECT * FROM Products ORDER BY id"