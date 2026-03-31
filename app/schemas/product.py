from pydantic import BaseModel, field_validator
from typing import Optional
   
class ProductCreate(BaseModel):
    name: str
    buying_price: float
    selling_price: float
    stock: float = 0.0
    unit: Optional[str] = "টি"
    @field_validator('selling_price')
    def selling_must_be_higher(cls, v, info):
        buying_price = info.data.get('buying_price')
        if buying_price is not None and v <= buying_price:
            raise ValueError('বিক্রির দাম কেনার দামের বেশি হতে হবে')
        return v
    
class ProductUpdate(BaseModel):
    name: Optional[str] = None
    buying_price: Optional[float] = None
    selling_price: Optional[float] = None
    stock: Optional[float] = None
    unit: Optional[str] = None
    
class ProductResponse(BaseModel):
    id: int
    name : str
    selling_price :float
    stock : float
    profit_margin : float
    unit: str = "টি"
    
    class Config:
        from_attributes = True

class ProductOwnerResponse(ProductResponse):
    buying_price: float