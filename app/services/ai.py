from groq import Groq
from app.core.config import settings

client = Groq(api_key=settings.GROQ_API_KEY)

def generate_report_insight(report_data: dict) -> str:
    prompt = f"""
তুমি একজন দক্ষ বিজনেস অ্যানালিস্ট (Business Analyst)। নিচের বিক্রয় তথ্য বিশ্লেষণ করে বাংলায় ৩/৪টি পূর্ণাঙ্গ বাক্যে অত্যন্ত কার্যকর একটি প্রফেশনাল এবং উৎসাহব্যঞ্জক insight দাও।

তারিখ: {report_data['date']}
মোট বিক্রয়: {report_data['total_sales']} টি
মোট আয়: {report_data['total_revenue']} টাকা
মোট লাভ: {report_data['total_profit']} টাকা
সেরা পণ্য: {', '.join(report_data['top_products'])}

১. লাভ-ক্ষতি বিশ্লেষণ করে সহজ বাংলায় ব্যবসার বর্তমান অবস্থা ও উন্নতির উপায় জানাও।
২.অচল পণ্যের আসল টাকা দ্রুত ফেরত পেতে সেরা পণ্যের সাথে মিলিয়ে 'কম্বো অফার'-এর আইডিয়া দাও। জনপ্রিয় পণ্যের স্টক নিশ্চিত করার গুরুত্ব মনে করিয়ে দাও।
"""
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=600,
        temperature=0.7
    )
    return response.choices[0].message.content