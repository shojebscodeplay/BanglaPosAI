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

১. লাভ বা ক্ষতির পরিমাণ বিশ্লেষণ করে ব্যবসার বর্তমান অবস্থা জানাও সহজ বাংলায় বলো আজকের ব্যবসা কেমন হলো এবং কী করলে ভালো হবে।
২. অচল মালের (Slow products) আসল টাকা দ্রুত ফেরত আনতে সেরা পণ্যের সাথে মিলিয়ে আকর্ষণীয় 'কম্বো বা বান্ডেল অফার' দেওয়ার প্র্যাকটিক্যাল আইডিয়া দাও। সেরা পণ্যের স্টক (Stock) নিশ্চিত করার তাগিদ দাও। যদি লাভ বা বিক্রয় ০ হয়, তবে হতাশ না করে কৌশল বদলানোর (যেমন: মার্কেটিং বা ডিসপ্লে পরিবর্তন) বুদ্ধি দাও।
৩. শেষ বাক্যে উৎসাহব্যঞ্জক লাইন যাতে দোকানি মনে করে আজই কিছু বদলাবে। ভাষা হবে উৎসাহব্যঞ্জক, প্রফেশনাল কিন্তু সরল।
"""
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=1000,
        temperature=0.6
    )
    return response.choices[0].message.content