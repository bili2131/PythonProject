from pydantic import BaseModel, ConfigDict, Field

from models.inventory_transaction import TransactionType


class StockChange(BaseModel):
    quantity: int = Field(gt=0)
    description: str = ""


class TransactionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    product_id: int | None
    transaction_type: TransactionType
    quantity: int
    description: str
    created_at: str