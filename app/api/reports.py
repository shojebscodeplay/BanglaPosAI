from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.dependencies import get_active_user
from app.schemas.report import DailyReportResponse,CustomPeriodReportResponse
from app.services.report import get_daily_report_service,get_custom_period_report_service
from fastapi.responses import StreamingResponse
from app.services.pdf import generate_daily_report_pdf, generate_custom_period_report_pdf 
from datetime import date
from app.core.exceptions import BusinessError

router = APIRouter(prefix="/api/reports", tags=["Reports"])


def _check_range(start_date: date, end_date: date):
    if start_date > end_date:
        raise BusinessError("শুরুর তারিখ শেষের তারিখের পরে হতে পারে না।")

@router.get("/daily", response_model=DailyReportResponse)
async def daily_report(
    ai: bool = True,   # ?ai=false for just the numbers (dashboard): faster, saves AI quota
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_active_user)
):
    return await get_daily_report_service(db, current_user.id, with_ai=ai)

@router.get("/daily/pdf")
async def daily_report_pdf(
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_active_user)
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
    

@router.get("/custom_period", response_model=CustomPeriodReportResponse)
async def custom_period_report(
    start_date: date,
    end_date: date,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_active_user)
):
    _check_range(start_date, end_date)
    return await get_custom_period_report_service(db, current_user.id, start_date, end_date)


@router.get("/custom_period/pdf")
async def custom_period_report_pdf(
    start_date : date,
    end_date : date,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_active_user)

):
    _check_range(start_date, end_date)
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