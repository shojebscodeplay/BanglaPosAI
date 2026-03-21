from pydantic import BaseModel, field_validator
from typing import Optional
   
class ProductCreate(BaseModel):
    name: str
    buying_price: float
    selling_price: float
    stock: int = 0

    @field_validator('selling_price')
    def selling_must_be_higher(cls, v, values):
        if 'buying_price' in values.data and v <= values.data['buying_price']:
            raise ValueError('বিক্রির দাম কেনার দামের বেশি হতে হবে')
        return v
    
class ProductUpdate(BaseModel):
    name: Optional[str] = None
    buying_price: Optional[float] = None
    selling_price: Optional[float] = None
    stock: Optional[int] = None
    
class ProductResponse(BaseModel):
    id: int
    name : str
    selling_price :float
    stock : int
    profit_margin : float
    
    class Config:
        from_attributes = True

class ProductOwnerResponse(ProductResponse):
    buying_price: float