from app.repositories.report import generate_daily_report, generate_custom_period_report
from app.schemas.report import DailyReportResponse, custom_periodReportResponse
from app.services.ai import generate_report_insight

async def get_daily_report_service(db, user_id):
    # ১. ডাটাবেস থেকে রিপোর্ট নিয়ে আসা
    report = await generate_daily_report(db, user_id)
    
    # ২. এআই ইনসাইট পাওয়ার চেষ্টা করা
    try:
        # এখানে নিশ্চিত করুন generate_report_insight ফাংশনটি async হলে await ব্যবহার করবেন
        insight = generate_report_insight({
            "date": report.date,
            "total_sales": report.total_sales,
            "total_revenue": report.total_revenue,
            "total_profit": report.total_profit,
            "top_products": report.top_products,
        })
    except Exception as e:
        # যদি এআই লিমিট শেষ হয়ে যায় বা এরর দেয়, তবে একটি ডিফল্ট মেসেজ দিন
        print(f"AI Service Error: {e}")
        insight = "বর্তমানে এআই বিশ্লেষণ লিমিট শেষ। আপনার ব্যবসার মূল তথ্যগুলো উপরে দেওয়া হয়েছে।"
    
    report.ai_insight = insight
    return report

async def get_custom_period_report_service(db, user_id, start_date, end_date):
    # ১. ডাটাবেস থেকে কাস্টম রিপোর্ট আনা
    report = await generate_custom_period_report(db, user_id, start_date, end_date)
    
    # ২. এআই ইনসাইট পাওয়ার চেষ্টা করা
    try:
        insight = generate_report_insight({
            "date": f"{report.start_date} থেকে {report.end_date}",
            "total_sales": report.total_sales,
            "total_revenue": report.total_revenue,
            "total_profit": report.total_profit,
            "top_products": report.top_products,
        })
    except Exception:
        insight = "কাস্টম পিরিয়ড বিশ্লেষণের জন্য এআই সার্ভিস এখন ব্যস্ত। পরে চেষ্টা করুন।"
    
    report.ai_insight = insight
    return report