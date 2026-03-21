from app.repositories.report import generate_daily_report
from app.schemas.report import DailyReportResponse

async def get_daily_report_service(db, user_id):
    return await generate_daily_report(db, user_id)