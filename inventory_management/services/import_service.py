import csv
import json
from collections.abc import Callable
from pathlib import Path

from models.customer import Customer
from models.product import Product
from services.customer_service import CustomerService
from services.product_service import ProductService
from utils.exceptions import ConflictError
from utils.logger import get_logger

DATA_DIR = Path(__file__).parent.parent / "data"
PRODUCT_COLUMNS = {"name", "description", "category", "price", "quantity", "minimum_stock"}
logger = get_logger(__name__)


class DataImporter:
    def __init__(self) -> None:
        self.products = ProductService()
        self.customers = CustomerService()

    @staticmethod
    def _find_file(file_name: str) -> Path:
        path = DATA_DIR / Path(file_name).name
        if not path.exists():
            raise FileNotFoundError(f"File {file_name} not found in data folder")
        return path

    @staticmethod
    def _import(rows: list, build: Callable, save: Callable, first_row: int) -> dict:
        added, errors = 0, []
        for number, row in enumerate(rows, start=first_row):
            try:
                save(build(row))
                added += 1
            except (ValueError, TypeError, KeyError, ConflictError) as error:
                errors.append(f"Row {number}: {error}")
        logger.info(f"Import finished: {added} added, {len(errors)} errors")
        return {"added": added, "errors": errors}

    @staticmethod
    def _product_from_row(row: dict) -> Product:
        return Product(row["name"], row["description"], row["category"],
                       float(row["price"]), int(row["quantity"]), int(row["minimum_stock"]))

    @staticmethod
    def _customer_from_row(row: dict) -> Customer:
        return Customer(row["full_name"], row["email"], row.get("phone", ""))

    def import_products_csv(self, file_name: str = "products.csv") -> dict:
        path = self._find_file(file_name)
        with open(path, encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file)
            missing = PRODUCT_COLUMNS - set(reader.fieldnames or [])
            if missing:
                raise ValueError(f"Missing columns: {', '.join(sorted(missing))}")
            rows = list(reader)
        return self._import(rows, self._product_from_row, self.products.add, first_row=2)

    def import_customers_json(self, file_name: str = "customers.json") -> dict:
        path = self._find_file(file_name)
        try:
            with open(path, encoding="utf-8") as file:
                data = json.load(file)
        except json.JSONDecodeError as error:
            raise ValueError(f"Invalid JSON file: {error}")
        if not isinstance(data, list):
            raise ValueError("JSON file must contain a list of customers")
        return self._import(data, self._customer_from_row, self.customers.add, first_row=1)