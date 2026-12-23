import random
from datetime import datetime, timedelta

from database.connection import get_connection
from services.customer_service import CustomerService
from services.order_service import OrderManager
from services.product_service import ProductService
from utils.exceptions import InsufficientStockError

random.seed(7)
products = [product for product in ProductService().search() if product.quantity > 0]
customers = CustomerService().search()
manager = OrderManager()
created = 0

for months_back in range(5, -1, -1):
    for _ in range(random.randint(2, 4)):
        chosen = random.sample(products, k=min(2, len(products)))
        items = [(product.id, random.randint(1, 2)) for product in chosen]
        try:
            order = manager.create(random.choice(customers).id, items)
        except InsufficientStockError:
            continue
        date = datetime.now() - timedelta(days=30 * months_back + random.randint(0, 20))
        with get_connection() as conn:
            conn.execute("UPDATE Orders SET created_at = ? WHERE id = ?",
                         (date.isoformat(), order.id))
        created += 1

print(f"{created} sample orders created")