from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.product import Product
from app.schemas.product import ProductCreate, ProductUpdate

class ProductRepository:

    def __init__(self, db: AsyncSession):
        self.db = db       

    async def create(self, user_id: int, data: ProductCreate, profit_margin: float) -> Product:
        product = Product(
            user_id=user_id,
            name=data.name,
            buying_price=data.buying_price,
            selling_price=data.selling_price,
            stock=data.stock,
            profit_margin=profit_margin,
            unit=data.unit
        )
        self.db.add(product)
        await self.db.commit()
        await self.db.refresh(product)
        return product
    
    async def get_all(self, user_id: int) -> list[Product]:
        result = await self.db.execute(
            select(Product).where(Product.user_id == user_id)
                           .where(Product.is_active == True)
        )
        return result.scalars().all()
    
    async def get_by_id(self, product_id: int, user_id: int) -> Product | None:
        result = await self.db.execute(
            select(Product).where(Product.id == product_id)
                           .where(Product.user_id == user_id)
        )
        return result.scalar_one_or_none()

    async def update(self, product: Product, data: ProductUpdate) -> Product:
        if data.name is not None:
            product.name = data.name
        if data.buying_price is not None:
            product.buying_price = data.buying_price
        if data.selling_price is not None:
            product.selling_price = data.selling_price
        if data.stock is not None:
            product.stock = data.stock
        if data.unit is not None:   # ← ADD
            product.unit = data.unit
        await self.db.commit()
        await self.db.refresh(product)
        return product
    async def delete(self, product: Product) -> None:
        product.is_active = False
        await self.db.commit()