from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.sale import Sale, SaleItem
from app.models.product import Product
from app.schemas.sale import SaleCreate
from sqlalchemy.orm import selectinload
from fastapi import HTTPException

async def create_sale(db: AsyncSession, user_id: int, sale_data: SaleCreate):
    total = 0.0
    sale_items = []
    # Only this shop's active products. Lock all rows in one query, in id order,
    # so concurrent sales can't both pass the stock check and can't deadlock
    # (each sale locks the same products in the same order).
    product_ids = sorted({item.product_id for item in sale_data.items})
    result = await db.execute(
        select(Product)
        .where(
            Product.id.in_(product_ids),
            Product.user_id == user_id,
            Product.is_active == True,
        )
        .order_by(Product.id)
        .with_for_update()
    )
    products = {p.id: p for p in result.scalars().all()}
    for item in sale_data.items:
        product = products.get(item.product_id)
        if product is None:
            raise HTTPException(status_code=404, detail=f"পণ্য পাওয়া যায়নি")

        if product.stock < item.quantity:
            raise HTTPException(
                status_code=400, 
                detail=f"'{product.name}' এর পর্যাপ্ত স্টক নেই। বর্তমান স্টক: {product.stock}"
            )
        total += float(item.quantity) * float(product.selling_price)
        product.stock -= item.quantity

        sale_items.append(SaleItem(
            product_id=item.product_id,
            quantity=item.quantity,
            unit_price=product.selling_price
        ))
    sale = Sale(
        total_amount=total,
        created_by=user_id,
        items=sale_items
    )
    
    db.add(sale)
    await db.commit()
    
    result = await db.execute(
        select(Sale)
        .options(selectinload(Sale.items))
        .where(Sale.id == sale.id)
    )
    return result.scalar_one()

async def get_all_sales(db: AsyncSession, user_id: int):
    result = await db.execute(
        select(Sale)
        .options(selectinload(Sale.items))
        .where(Sale.created_by == user_id)
        .order_by(Sale.id.desc())
    )
    return result.scalars().all()

async def get_sale_by_id(db: AsyncSession, sale_id: int, user_id: int):
    result = await db.execute(
        select(Sale)
        .options(selectinload(Sale.items).selectinload(SaleItem.product))
        .where(Sale.id== sale_id, Sale.created_by == user_id ))
    return result.scalar_one_or_none()