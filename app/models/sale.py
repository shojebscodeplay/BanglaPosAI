from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, column
from sqlalchemy.sql import func
from app.database import Base
from sqlalchemy import Numeric
from sqlalchemy.orm import relationship


class Sale(Base):
    __tablename__ = "sales"
    
    id = Column(Integer, primary_key=True, index=True)
    total_amount = Column(Numeric(10, 2), nullable=False)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, server_default=func.now())
    items = relationship("SaleItem", back_populates="sale")

class SaleItem(Base):
    __tablename__ = "sale_items"
    id = Column(Integer, primary_key=True, index=True)
    sale_id = Column(Integer, ForeignKey ("sales.id"))
    product_id = Column(Integer, ForeignKey("products.id"))
    quantity = Column(Float, nullable=False, default=0.0)
    unit_price = Column(Numeric(10, 2), nullable=False)
    sale = relationship("Sale", back_populates="items")   
    product = relationship("Product", back_populates="sale_items")

    
