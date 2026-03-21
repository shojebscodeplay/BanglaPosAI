from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.dependencies import get_current_user
from app.schemas.sale import SaleCreate, SaleResponse
from app.services.sale import create_sale_service,get_all_sales_service,get_sale_by_id_service
from typing import List
from fastapi import HTTPException
from fastapi.responses import StreamingResponse
from app.services.pdf import generate_receipt

router = APIRouter(prefix="/api/sales", tags=["Sales"])

@router.post("/", response_model=SaleResponse)
async def create_sale(
    sale_data:SaleCreate ,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    return await create_sale_service(db, current_user.id, sale_data)

@router.get("/", response_model=List[SaleResponse])
async def get_all_sales(
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    return await get_all_sales_service(db,current_user.id)

@router.get("/{sale_id}", response_model=SaleResponse)
async def get_sale(
    sale_id: int,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    sale = await get_sale_by_id_service(db, sale_id, current_user.id)
    if sale is None:
        raise HTTPException(status_code=404, detail="বিক্রয় পাওয়া যায়নি")
    return sale

@router.get("/{sale_id}/receipt")
async def download_receipt(
    sale_id: int,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    sale = await get_sale_by_id_service(db, sale_id, current_user.id)
    if sale is None:
        raise HTTPException(status_code=404, detail="বিক্রয় পাওয়া যায়নি")
    
    buffer = generate_receipt(
        sale=sale,
        owner_name = current_user.owner_name,
        shop_name = current_user.shop_name
    )
    
    return StreamingResponse(
        buffer,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=receipt_{sale_id}.pdf"}
    )
