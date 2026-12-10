import re
from groq import Groq
from app.core.config import settings

client = Groq(api_key=settings.GROQ_API_KEY, timeout=20.0, max_retries=1)

# Reasoning models (gpt-oss) accept a reasoning effort; keep it low for a short insight.
_EXTRA = {"reasoning_effort": "low"} if "gpt-oss" in settings.AI_MODEL else {}


def _plain(text: str) -> str:
    """Strip markdown the model may add — the UI and PDF show plain text."""
    text = re.sub(r"[*_#`]+", "", text)
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def generate_report_insight(report_data: dict) -> str:
    prompt = f"""
তুমি একজন দক্ষ বিজনেস অ্যানালিস্ট (Business Analyst)। নিচের বিক্রয় তথ্য বিশ্লেষণ করে বাংলায় ৩/৪টি পূর্ণাঙ্গ বাক্যে অত্যন্ত কার্যকর একটি প্রফেশনাল এবং উৎসাহব্যঞ্জক insight দাও।

সময়কাল: {report_data['date']}
মোট লেনদেন (রসিদ/বিক্রয়ের সংখ্যা, পণ্যের সংখ্যা নয়): {report_data['total_sales']} টি
মোট আয়: {report_data['total_revenue']:.2f} টাকা
মোট লাভ: {report_data['total_profit']:.2f} টাকা
সবচেয়ে বেশি বিক্রি হওয়া পণ্য: {', '.join(report_data['top_products']) or 'নেই'}

১. লাভ-ক্ষতি বিশ্লেষণ করে সহজ বাংলায় ব্যবসার বর্তমান অবস্থা ও উন্নতির উপায় জানাও।
২.অচল পণ্যের আসল টাকা দ্রুত ফেরত পেতে সেরা পণ্যের সাথে মিলিয়ে 'কম্বো অফার'-এর আইডিয়া দাও। জনপ্রিয় পণ্যের স্টক নিশ্চিত করার গুরুত্ব মনে করিয়ে দাও।

শুধু সাধারণ লেখা দাও — কোনো markdown, তারকা চিহ্ন (*) বা শিরোনাম নয়।
"""
    response = client.chat.completions.create(
        model=settings.AI_MODEL,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=1200,   # reasoning models spend part of this before answering
        temperature=0.7,
        **_EXTRA,
    )
    content = response.choices[0].message.content
    if not content:
        raise RuntimeError(f"empty AI response (finish_reason={response.choices[0].finish_reason})")
    return _plain(content)
