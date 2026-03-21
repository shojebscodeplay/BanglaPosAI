from app.repositories.product import ProductRepository
from app.schemas.product import ProductCreate, ProductUpdate
from app.core.exceptions import NotFound, BusinessError

class ProductService:

    def __init__(self, repo: ProductRepository):
        self.repo = repo

    def _calculate_margin(self, buying: float, selling: float) -> float:
        return round(((selling - buying) / selling) * 100, 2)

    async def create(self, user_id: int, data: ProductCreate):
        if data.selling_price <= data.buying_price:
            raise BusinessError("বিক্রির দাম কেনার দামের বেশি হতে হবে")
        profit_margin = self._calculate_margin(data.buying_price, data.selling_price)
        return await self.repo.create(user_id, data, profit_margin)

    async def get_all(self, user_id: int):
        return await self.repo.get_all(user_id)

    async def get_by_id(self, product_id: int, user_id: int):
        product = await self.repo.get_by_id(product_id, user_id)
        if not product:
            raise NotFound("Product")
        return product

    async def update(self, product_id: int, user_id: int, data: ProductUpdate):
        product = await self.repo.get_by_id(product_id, user_id)
        if not product:
            raise NotFound("Product")
        return await self.repo.update(product, data)

    async def delete(self, product_id: int, user_id: int):
        product = await self.repo.get_by_id(product_id, user_id)
        if not product:
            raise NotFound("Product")
        await self.repo.delete(product)
        return {"message": "Product মুছে ফেলা হয়েছে"}