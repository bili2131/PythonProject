from collections import Counter

import numpy as np
import pandas as pd

from database import queries
from database.connection import get_connection


class DataAnalyzer:
    def __init__(self) -> None:
        with get_connection() as conn:
            sales = pd.read_sql_query(queries.SALES_QUERY, conn)
            self.orders = pd.read_sql_query(queries.ORDERS_QUERY, conn)
            self.products = pd.read_sql_query(queries.PRODUCTS_QUERY, conn)
        self.sales = sales[sales["status"] != "CANCELLED"]
        self.active_orders = self.orders[self.orders["status"] != "CANCELLED"]

    def summary(self) -> dict:
        totals = self.active_orders["total_price"].to_numpy()
        has_orders = totals.size > 0
        return {
            "total_sales": round(float(np.sum(totals)), 2),
            "total_orders": len(self.orders),
            "orders_by_status": {status: int(count) for status, count
                                 in self.orders["status"].value_counts().items()},
            "average_order": round(float(np.mean(totals)), 2) if has_orders else 0.0,
            "median_order": round(float(np.median(totals)), 2) if has_orders else 0.0,
            "low_stock_count": len(self.low_stock()),
        }

    def top_products(self, n: int = 5) -> list[dict]:
        counter = Counter()
        for name, quantity in zip(self.sales["product_name"], self.sales["quantity"]):
            counter[name] += int(quantity)
        return [{"product": name, "quantity": quantity}
                for name, quantity in counter.most_common(n)]

    def top_revenue_products(self, n: int = 5) -> list[dict]:
        revenue = self.sales.groupby("product_name")["subtotal"].sum().nlargest(n)
        return [{"product": name, "revenue": round(float(value), 2)}
                for name, value in revenue.items()]

    def monthly_sales(self) -> list[dict]:
        if self.active_orders.empty:
            return []
        dates = pd.to_datetime(self.active_orders["created_at"], format="ISO8601")
        monthly = self.active_orders.groupby(dates.dt.strftime("%Y-%m"))["total_price"].sum()
        return [{"month": month, "sales": round(float(value), 2)}
                for month, value in monthly.items()]

    def sales_by_category(self) -> list[dict]:
        categories = (self.sales.groupby("category")["subtotal"].sum()
                      .sort_values(ascending=False))
        return [{"category": name, "sales": round(float(value), 2)}
                for name, value in categories.items()]

    def low_stock(self) -> list[dict]:
        low = self.products[self.products["quantity"] < self.products["minimum_stock"]]
        return low[["id", "name", "quantity", "minimum_stock"]].to_dict("records")