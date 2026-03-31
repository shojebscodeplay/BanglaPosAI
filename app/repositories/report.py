from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from datetime import date
from app.models.sale import Sale, SaleItem
from app.models.product import Product
from sqlalchemy import func
from sqlalchemy.orm import selectinload
from app.schemas.report import DailyReportResponse, custom_periodReportResponse
from datetime import date,timedelta
async def get_all_sales_today(db: AsyncSession, user_id: int):
    result = await db.execute(
        select(Sale)
        .options(
        selectinload(Sale.items).selectinload(SaleItem.product))
        .where(func.date(Sale.created_at) == date.today(),
                   Sale.created_by == user_id))
    return result.scalars().all()


async def generate_daily_report(db: AsyncSession, user_id: int):
    sales = await get_all_sales_today(db, user_id)
    
    total_revenue = 0.0
    total_profit = 0.0
    product_count = {}  # {product_name: quantity}
    
    for sale in sales:
        for item in sale.items:
            total_revenue += float(item.quantity) * float(item.unit_price)            
            current_item_profit = (float(item.unit_price) - float(item.product.buying_price)) * float(item.quantity)
            total_profit += current_item_profit
            name = item.product.name
            product_count[name] = product_count.get(name, 0) + item.quantity
    
    return DailyReportResponse(
    date=str(date.today()),
    total_sales=len(sales),
    total_revenue=total_revenue,
    total_profit=total_profit,
    top_products = sorted(product_count, key=product_count.get, reverse=True)[:3] )
    
async def get_sales_by_range(db: AsyncSession, user_id: int, start_date: date, end_date: date):
    print(f"DEBUG: user_id={user_id}, start={start_date}, end={end_date}")
    result = await db.execute(
        select(Sale)
        .options(
        selectinload(Sale.items).selectinload(SaleItem.product))
        .where(
            Sale.created_by == user_id,
            Sale.created_at >= start_date,
            Sale.created_at <= end_date + timedelta(days=1)
        )
    )
    return result.scalars().all()


async def generate_custom_period_report(db: AsyncSession,user_id: int, start_date: date, end_date: date):

    sales = await get_sales_by_range(db, user_id, start_date, end_date)
    total_revenue = 0.0
    total_profit = 0.0
    product_count = {}
    for sale in sales:
        for item in sale.items:
            total_revenue += float(item.quantity) * float(item.unit_price)            
            current_item_profit = (float(item.unit_price) - float(item.product.buying_price)) * float(item.quantity)
            total_profit += current_item_profit
            name = item.product.name
            product_count[name] = product_count.get(name, 0) + item.quantity
    
    return custom_periodReportResponse(
    start_date=str(start_date),
    end_date=str(end_date),
    total_sales=len(sales),
    total_revenue=total_revenue,
    total_profit=total_profit,
    top_products = sorted(product_count, key=product_count.get, reverse=True)[:3] )
    