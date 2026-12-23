from fastapi import APIRouter

from schemas.inventory_schema import StockChange, TransactionResponse
from schemas.product_schema import ProductResponse
from services.inventory_service import InventoryManager
from services.product_service import ProductService

router = APIRouter(prefix="/inventory", tags=["Inventory"])
manager = InventoryManager()
product_service = ProductService()


@router.get("", response_model=list[ProductResponse])
def get_inventory():
    return product_service.search()


@router.get("/out-of-stock", response_model=list[ProductResponse])
def get_out_of_stock():
    return manager.out_of_stock()


@router.get("/transactions", response_model=list[TransactionResponse])
def get_transactions(product_id: int | None = None):
    return manager.history(product_id)


@router.post("/{product_id}/add", response_model=ProductResponse)
def add_stock(product_id: int, data: StockChange):
    return manager.add_stock(product_id, data.quantity, data.description)


@router.post("/{product_id}/remove", response_model=ProductResponse)
def remove_stock(product_id: int, data: StockChange):
    return manager.remove_stock(product_id, data.quantity, data.description)