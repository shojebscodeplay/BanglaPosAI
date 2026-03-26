from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.dependencies import get_current_user
from app.schemas.report import DailyReportResponse,custom_periodReportResponse
from app.services.report import get_daily_report_service,get_custom_period_report_service
from fastapi.responses import StreamingResponse
from app.services.pdf import generate_daily_report_pdf, generate_custom_period_report_pdf 
from datetime import date

router = APIRouter(prefix="/api/reports", tags=["Reports"])

@router.get("/daily", response_model=DailyReportResponse)
async def daily_report(
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    return await get_daily_report_service(db, current_user.id)

@router.get("/daily/pdf")
async def daily_report_pdf(
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    report = await get_daily_report_service(db, current_user.id)
    buffer = generate_daily_report_pdf(
        report=report,
        shop_name=current_user.shop_name,
        owner_name=current_user.owner_name
    )
    return StreamingResponse(
        buffer,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=daily_report_{report.date}.pdf"}
    )
    

@router.get("/custom_period", response_model=custom_periodReportResponse)
async def custom_period_report(
    start_date: date,
    end_date: date,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    return await get_custom_period_report_service(db, current_user.id, start_date, end_date)


@router.get("/custom_period/pdf")
async def custom_period_report_pdf(
    start_date : date,
    end_date : date,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)

):
    report = await get_custom_period_report_service(db, current_user.id, start_date, end_date)
    buffer = generate_custom_period_report_pdf(
        report=report,
        shop_name=current_user.shop_name,
        owner_name=current_user.owner_name
    )
    return StreamingResponse(
        buffer,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=custom_period_report_{report.start_date}.pdf"}
    )