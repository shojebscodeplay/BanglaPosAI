from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.dependencies import get_current_user
from app.schemas.report import DailyReportResponse
from app.services.report import get_daily_report_service
from fastapi.responses import StreamingResponse
from app.services.pdf import generate_daily_report_pdf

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