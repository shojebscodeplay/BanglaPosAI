from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories.sale import create_sale,get_all_sales, get_sale_by_id
from app.schemas.sale import SaleCreate,SaleResponse


async def create_sale_service(db: AsyncSession, user_id: int, sale_data: SaleCreate):
    return await create_sale(db, user_id, sale_data)

async def get_all_sales_service(db: AsyncSession, user_id: int):
    return await get_all_sales(db, user_id)

async def get_sale_by_id_service(db: AsyncSession, sale_id:int, user_id: int):
    return await get_sale_by_id(db, sale_id ,user_id)