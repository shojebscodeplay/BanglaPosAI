import asyncio
import logging
from app.repositories.report import generate_daily_report, generate_custom_period_report
from app.services.ai import generate_report_insight

logger = logging.getLogger(__name__)

NO_SALES = "এই সময়ে কোনো বিক্রয় হয়নি, তাই AI বিশ্লেষণ দেওয়া হয়নি। বিক্রয় হলে এখানে পরামর্শ দেখা যাবে।"
AI_DOWN = "এই মুহূর্তে AI বিশ্লেষণ পাওয়া যাচ্ছে না। একটু পরে আবার চেষ্টা করুন। আপনার ব্যবসার মূল তথ্যগুলো উপরে দেওয়া আছে।"


async def _insight(report, period_label: str) -> str:
    if report.total_sales == 0:
        return NO_SALES
    try:
        # Groq client is synchronous — run it in a thread so the event loop isn't blocked
        return await asyncio.to_thread(generate_report_insight, {
            "date": period_label,
            "total_sales": report.total_sales,
            "total_revenue": report.total_revenue,
            "total_profit": report.total_profit,
            "top_products": report.top_products,
        })
    except Exception:
        logger.exception("AI insight failed")
        return AI_DOWN


async def get_daily_report_service(db, user_id, with_ai: bool = True):
    report = await generate_daily_report(db, user_id)
    if with_ai:
        report.ai_insight = await _insight(report, report.date)
    return report


async def get_custom_period_report_service(db, user_id, start_date, end_date):
    report = await generate_custom_period_report(db, user_id, start_date, end_date)
    report.ai_insight = await _insight(report, f"{report.start_date} থেকে {report.end_date}")
    return report
