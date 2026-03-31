from pydantic import BaseModel
from typing import List
from datetime import datetime

class SaleItemCreate(BaseModel):
    product_id: int
    quantity: float          # int → float

class SaleCreate(BaseModel):
    items: List[SaleItemCreate]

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