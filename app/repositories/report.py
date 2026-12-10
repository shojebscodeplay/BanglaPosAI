from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo
from app.core.config import settings
from app.models.sale import Sale, SaleItem
from app.schemas.report import DailyReportResponse, CustomPeriodReportResponse


def shop_today() -> date:
    return datetime.now(ZoneInfo(settings.SHOP_TIMEZONE)).date()


# created_at is a naive timestamp written by now() in the DB server's own
# timezone (Asia/Dhaka locally, UTC on Supabase). Convert it to shop-local time
# in SQL so the day boundaries are right whatever the server's timezone is.
_created_at_local = func.timezone(
    settings.SHOP_TIMEZONE,
    func.timezone(func.current_setting("TimeZone"), Sale.created_at),
)


async def get_sales_by_range(db: AsyncSession, user_id: int, start_date: date, end_date: date):
    start = datetime.combine(start_date, time.min)
    end = datetime.combine(end_date + timedelta(days=1), time.min)
    result = await db.execute(
        select(Sale)
        .options(selectinload(Sale.items).selectinload(SaleItem.product))
        .where(
            Sale.created_by == user_id,
            _created_at_local >= start,
            _created_at_local < end,
        )
    )
    return result.scalars().all()


async def generate_daily_report(db: AsyncSession, user_id: int):
    today = shop_today()  # once, so the date label matches the sales fetched
    sales = await get_sales_by_range(db, user_id, today, today)
    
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
    date=str(today),
    total_sales=len(sales),
    total_revenue=total_revenue,
    total_profit=total_profit,
    top_products = sorted(product_count, key=product_count.get, reverse=True)[:3] )
    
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
    
    return CustomPeriodReportResponse(
    start_date=str(start_date),
    end_date=str(end_date),
    total_sales=len(sales),
    total_revenue=total_revenue,
    total_profit=total_profit,
    top_products = sorted(product_count, key=product_count.get, reverse=True)[:3] )
    