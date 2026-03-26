from groq import Groq
from app.core.config import settings

client = Groq(api_key=settings.GROQ_API_KEY)

def generate_report_insight(report_data: dict) -> str:
    prompt = f"""
তুমি একজন ব্যবসায়িক বিশ্লেষক। নিচের বিক্রয় তথ্য বিশ্লেষণ করে বাংলায় ৩-৪ বাক্যে insight দাও।

তারিখ: {report_data['date']}
মোট বিক্রয়: {report_data['total_sales']} টি
মোট আয়: {report_data['total_revenue']} টাকা
মোট লাভ: {report_data['total_profit']} টাকা
সেরা পণ্য: {', '.join(report_data['top_products'])}

সহজ বাংলায় বলো আজকের ব্যবসা কেমন হলো এবং কী করলে ভালো হবে।
"""
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=500,
    )
    return response.choices[0].message.content