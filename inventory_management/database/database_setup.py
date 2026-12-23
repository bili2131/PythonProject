from database.connection import get_connection

CREATE_TABLES = """
CREATE TABLE IF NOT EXISTS Products (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT,
    category TEXT NOT NULL,
    price REAL NOT NULL CHECK (price >= 0),
    quantity INTEGER NOT NULL CHECK (quantity >= 0),
    minimum_stock INTEGER NOT NULL CHECK (minimum_stock >= 0),
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS Customers (
    id INTEGER PRIMARY KEY,
    full_name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    phone TEXT,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS Orders (
    id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL,
    total_price REAL NOT NULL,
    status TEXT NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY (customer_id) REFERENCES Customers (id)
);

CREATE TABLE IF NOT EXISTS OrderItems (
    id INTEGER PRIMARY KEY,
    order_id INTEGER NOT NULL,
    product_id INTEGER,
    product_name TEXT NOT NULL,
    quantity INTEGER NOT NULL,
    unit_price REAL NOT NULL,
    subtotal REAL NOT NULL,
    FOREIGN KEY (order_id) REFERENCES Orders (id),
    FOREIGN KEY (product_id) REFERENCES Products (id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS InventoryTransactions (
    id INTEGER PRIMARY KEY,
    product_id INTEGER,
    transaction_type TEXT NOT NULL,
    quantity INTEGER NOT NULL,
    created_at TEXT NOT NULL,
    description TEXT,
    FOREIGN KEY (product_id) REFERENCES Products (id) ON DELETE SET NULL
);
"""


def create_tables() -> None:
    with get_connection() as conn:
        conn.executescript(CREATE_TABLES)


if __name__ == "__main__":
    create_tables()
    print("Tables created")