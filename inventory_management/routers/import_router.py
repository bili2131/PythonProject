from fastapi import APIRouter

from services.import_service import DataImporter

router = APIRouter(prefix="/import", tags=["Import"])
importer = DataImporter()


@router.post("/products")
def import_products(file_name: str = "products.csv"):
    return importer.import_products_csv(file_name)


@router.post("/customers")
def import_customers(file_name: str = "customers.json"):
    return importer.import_customers_json(file_name)