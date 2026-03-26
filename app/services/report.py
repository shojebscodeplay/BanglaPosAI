from app.repositories.report import generate_daily_report, generate_custom_period_report
from app.schemas.report import DailyReportResponse, custom_periodReportResponse
from app.services.ai import generate_report_insight

async def get_daily_report_service(db, user_id):
    report = await generate_daily_report(db, user_id)
    
    insight = generate_report_insight({
        "date": report.date,
        "total_sales": report.total_sales,
        "total_revenue": report.total_revenue,
        "total_profit": report.total_profit,
        "top_products": report.top_products,
    })
    
    report.ai_insight = insight
    return report

async def get_custom_period_report_service(db, user_id, start_date, end_date):
    report = await generate_custom_period_report(db, user_id, start_date, end_date)
    
    insight = generate_report_insight({
        "date": f"{report.start_date} থেকে {report.end_date}",
        "total_sales": report.total_sales,
        "total_revenue": report.total_revenue,
        "total_profit": report.total_profit,
        "top_products": report.top_products,
    })
    
    report.ai_insight = insight
    return report