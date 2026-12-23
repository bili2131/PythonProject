from fastapi import APIRouter

from models.customer import Customer
from schemas.customer_schema import CustomerCreate, CustomerResponse, CustomerUpdate
from services.customer_service import CustomerService
from schemas.order_schema import OrderResponse
from services.order_service import OrderManager

router = APIRouter(prefix="/customers", tags=["Customers"])
service = CustomerService()


@router.get("", response_model=list[CustomerResponse])
def get_customers(name: str | None = None):
    return service.search(name)


@router.get("/{customer_id}", response_model=CustomerResponse)
def get_customer(customer_id: int):
    return service.get(customer_id)


@router.post("", response_model=CustomerResponse, status_code=201)
def create_customer(data: CustomerCreate):
    return service.add(Customer(**data.model_dump()))


@router.put("/{customer_id}", response_model=CustomerResponse)
def update_customer(customer_id: int, data: CustomerUpdate):
    return service.update(customer_id, data.model_dump(exclude_none=True))


@router.delete("/{customer_id}", status_code=204)
def delete_customer(customer_id: int) -> None:
    service.delete(customer_id)



@router.get("/{customer_id}/orders", response_model=list[OrderResponse])
def get_customer_orders(customer_id: int):
    service.get(customer_id)
    return OrderManager().search(customer_id=customer_id)