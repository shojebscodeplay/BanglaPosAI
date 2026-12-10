from pydantic import BaseModel, Field, field_validator
from typing import Optional

class ProductCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    buying_price: float = Field(ge=0)
    selling_price: float = Field(gt=0)
    stock: float = Field(default=0.0, ge=0)
    unit: str = Field(default="টি", min_length=1, max_length=20)
    @field_validator('selling_price')
    def selling_must_be_higher(cls, v, info):
        buying_price = info.data.get('buying_price')
        if buying_price is not None and v <= buying_price:
            raise ValueError('বিক্রির দাম কেনার দামের বেশি হতে হবে')
        return v
    
class ProductUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    buying_price: Optional[float] = Field(default=None, ge=0)
    selling_price: Optional[float] = Field(default=None, gt=0)
    stock: Optional[float] = Field(default=None, ge=0)
    unit: Optional[str] = Field(default=None, min_length=1, max_length=20)
    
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