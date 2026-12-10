from pydantic import BaseModel, Field
from typing import List
from datetime import datetime

class SaleItemCreate(BaseModel):
    product_id: int
    quantity: float = Field(gt=0)   # negative quantity would add stock back

class SaleCreate(BaseModel):
    items: List[SaleItemCreate] = Field(min_length=1)

class SaleItemResponse(BaseModel):
    id: int
    product_id: int
    quantity: float          # int → float
    unit_price: float

    class Config:
        from_attributes = True

class SaleResponse(BaseModel):
    id: int
    total_amount: float
    created_by: int
    created_at: datetime
    items: List[SaleItemResponse]

    class Config:
        from_attributes = True