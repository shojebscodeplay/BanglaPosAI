from fpdf import FPDF
from io import BytesIO
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT_PATH = os.path.join(BASE_DIR, "fonts", "Kalpurush-Regular.ttf")

class PDF(FPDF):
    def __init__(self):
        super().__init__()
        self.add_font("Kalpurush", fname=FONT_PATH)
        self.set_font("Kalpurush", size=10)
        self.set_margins(4, 4, 4)
        self.set_auto_page_break(auto=True, margin=4)

    def divider(self):
        self.set_draw_color(0, 0, 0)
        self.line(self.get_x(), self.get_y(), self.get_x() + 72, self.get_y())
        self.ln(2)

    def row(self, text, size=10, align="L", bold=False):
        self.set_font_size(size)
        self.multi_cell(72, size * 0.5, text, align=align)
        self.ln(1)


def generate_receipt(sale, owner_name: str, shop_name: str) -> BytesIO:
    pdf = PDF()
    pdf.add_page(format=(80, 200))
    pdf.set_text_shaping(True)

    pdf.row(shop_name, size=13, align="C")
    pdf.row(f"মালিক: {owner_name}", size=9, align="C")
    pdf.divider()
    pdf.row(f"রসিদ নং: #{sale.id}", size=9)
    pdf.row(f"তারিখ: {sale.created_at.strftime('%d/%m/%Y %H:%M')}", size=9)
    pdf.divider()
    pdf.row("পণ্য          পরিমাণ     মূল্য", size=9)
    pdf.divider()

    for item in sale.items:
        total = float(item.unit_price) * float(item.quantity)
        pdf.row(f"{item.product.name}   {item.quantity}   ৳{total:.0f}", size=9)

    pdf.divider()
    pdf.row(f"মোট: ৳{float(sale.total_amount):.0f}", size=11, align="R")
    pdf.divider()
    pdf.row("ধন্যবাদ! আবার আসবেন", size=9, align="C")

    buffer = BytesIO()
    pdf.output(buffer)
    buffer.seek(0)
    return buffer


def generate_daily_report_pdf(report, shop_name: str, owner_name: str) -> BytesIO:
    pdf = PDF()
    pdf.add_page(format=(80, 250))
    pdf.set_text_shaping(True)

    pdf.row(shop_name, size=13, align="C")
    pdf.row(f"মালিক: {owner_name}", size=9, align="C")
    pdf.divider()
    pdf.row(f"দৈনিক রিপোর্ট — {report.date}", size=10, align="C")
    pdf.divider()
    pdf.row(f"মোট লেনদেন: {report.total_sales} টি", size=9)
    pdf.row(f"মোট আয়: ৳{report.total_revenue:.0f}", size=9)
    pdf.row(f"মোট লাভ: ৳{report.total_profit:.0f}", size=9)
    pdf.divider()
    pdf.row("সেরা পণ্য:", size=9)
    for i, p in enumerate(report.top_products, 1):
        pdf.row(f"{i}. {p}", size=9)
    pdf.divider()
    pdf.row("AI বিশ্লেষণ:", size=9)
    pdf.row(report.ai_insight, size=9)

    buffer = BytesIO()
    pdf.output(buffer)
    buffer.seek(0)
    return buffer

def generate_custom_period_report_pdf(report, shop_name: str, owner_name: str) -> BytesIO:
    pdf = PDF()
    pdf.add_page(format=(80, 250))
    pdf.set_text_shaping(True)

    pdf.row(shop_name, size=13, align="C")
    pdf.row(f"মালিক: {owner_name}", size=9, align="C")
    pdf.divider()
    pdf.row(f"রিপোর্ট — {report.start_date} থেকে {report.end_date}", size=10, align="C")
    pdf.divider()
    pdf.row(f"মোট লেনদেন: {report.total_sales} টি", size=9)
    pdf.row(f"মোট আয়: ৳{report.total_revenue:.0f}", size=9)
    pdf.row(f"মোট লাভ: ৳{report.total_profit:.0f}", size=9)
    pdf.divider()
    pdf.row("সেরা পণ্য:", size=9)
    for i, p in enumerate(report.top_products, 1):
        pdf.row(f"{i}. {p}", size=9)
    pdf.divider()
    pdf.row("AI বিশ্লেষণ:", size=9)
    pdf.row(report.ai_insight, size=9)

    buffer = BytesIO()
    pdf.output(buffer)
    buffer.seek(0)
    return buffer