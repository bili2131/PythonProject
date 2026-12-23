from typing import Literal

from fastapi import APIRouter

from models.product import Product
from schemas.product_schema import ProductCreate, ProductResponse, ProductUpdate
from services.product_service import ProductService

router = APIRouter(prefix="/products", tags=["Products"])
service = ProductService()


@router.get("", response_model=list[ProductResponse])
def get_all_products():
    return service.search()


@router.get("/search", response_model=list[ProductResponse])
def search_products(name: str | None = None, category: str | None = None,
                    min_price: float | None = None, max_price: float | None = None,
                    sort_by: Literal["price", "quantity"] | None = None,
                    descending: bool = False):
    return service.search(name, category, min_price, max_price, sort_by, descending)


@router.get("/low-stock", response_model=list[ProductResponse])
def get_low_stock():
    return service.low_stock()


@router.get("/{product_id}", response_model=ProductResponse)
def get_product(product_id: int):
    return service.get(product_id)


@router.post("", response_model=ProductResponse, status_code=201)
def create_product(data: ProductCreate):
    return service.add(Product(**data.model_dump()))


@router.put("/{product_id}", response_model=ProductResponse)
def update_product(product_id: int, data: ProductUpdate):
    return service.update(product_id, data.model_dump(exclude_none=True))


@router.delete("/{product_id}", status_code=204)
def delete_product(product_id: int) -> None:
    service.delete(product_id)