from sqlite3 import IntegrityError

from database import queries
from database.connection import get_connection
from models.customer import Customer
from utils.exceptions import ConflictError, CustomerNotFoundError


class CustomerService:
    def add(self, customer: Customer) -> Customer:
        try:
            with get_connection() as conn:
                customer.id = queries.insert_customer(conn, customer)
        except IntegrityError:
            raise ConflictError("Email already exists")
        return customer

    def get(self, customer_id: int) -> Customer:
        with get_connection() as conn:
            row = queries.select_customer(conn, customer_id)
        if row is None:
            raise CustomerNotFoundError(f"Customer {customer_id} not found")
        return Customer.from_row(row)

    def search(self, name: str | None = None) -> list[Customer]:
        with get_connection() as conn:
            rows = queries.search_customers(conn, name)
        return [Customer.from_row(row) for row in rows]

    def update(self, customer_id: int, changes: dict) -> Customer:
        customer = self.get(customer_id)
        for field, value in changes.items():
            setattr(customer, field, value)
        try:
            with get_connection() as conn:
                queries.update_customer(conn, customer)
        except IntegrityError:
            raise ConflictError("Email already exists")
        return customer

    def delete(self, customer_id: int) -> None:
        self.get(customer_id)
        with get_connection() as conn:
            if queries.customer_has_orders(conn, customer_id):
                raise ConflictError("Cannot delete a customer with orders")
            queries.delete_customer(conn, customer_id)