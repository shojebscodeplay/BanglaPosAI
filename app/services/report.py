from app.repositories.report import generate_daily_report, generate_custom_period_report
from app.schemas.report import DailyReportResponse, custom_periodReportResponse

async def get_daily_report_service(db, user_id):
    return await generate_daily_report(db, user_id)

async def get_custom_period_report_service(db, user_id, start_date, end_date):
    return await generate_custom_period_report(db, user_id, start_date, end_date)