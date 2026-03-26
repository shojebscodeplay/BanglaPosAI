from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from io import BytesIO
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT_PATH = os.path.join(BASE_DIR, "fonts", "HindSiliguri-Regular.ttf")

pdfmetrics.registerFont(TTFont("HindSiliguri", FONT_PATH))

def generate_receipt(sale, owner_name: str, shop_name: str) -> BytesIO:
    buffer = BytesIO()

    # Thermal receipt width — 80mm
    W = 80 * mm

    # Calculate dynamic height based on items
    base_height = 120 * mm
    item_height = len(sale.items) * 12 * mm
    H = base_height + item_height

    c = canvas.Canvas(buffer, pagesize=(W, H))

    # ── Header ──
    c.setFont("HindSiliguri", 14)
    c.drawCentredString(W / 2, H - 20, shop_name)

    c.setFont("HindSiliguri", 9)
    c.drawCentredString(W / 2, H - 34, f"মালিক: {owner_name}")

    # ── Divider ──
    c.line(5, H - 42, W - 5, H - 42)

    # ── Receipt Info ──
    c.setFont("HindSiliguri", 9)
    c.drawString(5, H - 54, f"রসিদ নং: #{sale.id}")
    c.drawString(5, H - 66, f"তারিখ: {sale.created_at.strftime('%d/%m/%Y %H:%M')}")

    # ── Divider ──
    c.line(5, H - 74, W - 5, H - 74)

    # ── Column Headers ──
    c.setFont("HindSiliguri", 9)
    c.drawString(5, H - 85, "পণ্য")
    c.drawString(130, H - 85, "পরিমাণ")
    c.drawString(175, H - 85, "মূল্য")

    c.line(5, H - 91, W - 5, H - 91)

    # ── Items ──
    y = H - 103
    for item in sale.items:
        c.setFont("HindSiliguri", 9)
        c.drawString(5, y, item.product.name)
        c.drawString(130, y, str(item.quantity))
        c.drawString(175, y, f"\u09f3{float(item.unit_price) * item.quantity:.0f}")
        y -= 14

    # ── Total ──
    c.line(5, y - 4, W - 5, y - 4)
    c.setFont("HindSiliguri", 10)
    c.drawString(100, y - 16, "মোট:")
    c.drawString(175, y - 16, f"\u09f3{float(sale.total_amount):.0f}")

    # ── Footer ──
    c.line(5, y - 24, W - 5, y - 24)
    c.setFont("HindSiliguri", 9)
    c.drawCentredString(W / 2, y - 36, "ধন্যবাদ! আবার আসবেন \U0001f64f")

    c.save()
    buffer.seek(0)
    return buffer



def generate_custom_period_report_pdf(
    report,
    shop_name: str,
    owner_name: str
) -> BytesIO:
    buffer = BytesIO()

    W = 80 * mm
    base_height = 120 * mm
    product_height = len(report.top_products) * 12 * mm
    H = base_height + product_height

    c = canvas.Canvas(buffer, pagesize=(W, H))

    # ── Header ──
    c.setFont("HindSiliguri", 14)
    c.drawCentredString(W / 2, H - 20, shop_name)

    c.setFont("HindSiliguri", 9)
    c.drawCentredString(W / 2, H - 34, f"মালিক: {owner_name}")

    c.line(5, H - 42, W - 5, H - 42)

    # ── Title ──
    c.setFont("HindSiliguri", 10)
    c.drawCentredString(W / 2, H - 54, f" রিপোর্ট — {report.start_date} থেকে {report.end_date}")

    c.line(5, H - 62, W - 5, H - 62)

    # ── Summary ──
    c.setFont("HindSiliguri", 9)
    c.drawString(5, H - 74, f"মোট লেনদেন: {report.total_sales} টি")
    c.drawString(5, H - 86, f"মোট আয়:    \u09f3{report.total_revenue:.0f}")
    c.drawString(5, H - 98, f"মোট লাভ:   \u09f3{report.total_profit:.0f}")

    c.line(5, H - 106, W - 5, H - 106)

    # ── Top Products ──
    c.setFont("HindSiliguri", 9)
    c.drawString(5, H - 118, "সেরা পণ্য:")

    y = H - 130
    for i, product in enumerate(report.top_products, 1):
        c.drawString(10, y, f"{i}. {product}")
        y -= 14

    c.line(5, y - 4, W - 5, y - 4)

    # ── Advice ──
    c.setFont("HindSiliguri", 9)
    c.drawCentredString(W / 2, y - 16, "AI বিশ্লেষণ শীঘ্রই আসছে \U0001f916")

    c.save()
    buffer.seek(0)
    return buffer


def generate_daily_report_pdf(
    report,
    shop_name: str,
    owner_name: str
) -> BytesIO:
    buffer = BytesIO()

    W = 80 * mm
    base_height = 120 * mm
    product_height = len(report.top_products) * 12 * mm
    H = base_height + product_height

    c = canvas.Canvas(buffer, pagesize=(W, H))

    # ── Header ──
    c.setFont("HindSiliguri", 14)
    c.drawCentredString(W / 2, H - 20, shop_name)

    c.setFont("HindSiliguri", 9)
    c.drawCentredString(W / 2, H - 34, f"মালিক: {owner_name}")

    c.line(5, H - 42, W - 5, H - 42)

    # ── Title ──
    c.setFont("HindSiliguri", 10)
    c.drawCentredString(W / 2, H - 54, f"দৈনিক রিপোর্ট — {report.date}")

    c.line(5, H - 62, W - 5, H - 62)

    # ── Summary ──
    c.setFont("HindSiliguri", 9)
    c.drawString(5, H - 74, f"মোট লেনদেন: {report.total_sales} টি")
    c.drawString(5, H - 86, f"মোট আয়:    \u09f3{report.total_revenue:.0f}")
    c.drawString(5, H - 98, f"মোট লাভ:   \u09f3{report.total_profit:.0f}")

    c.line(5, H - 106, W - 5, H - 106)

    # ── Top Products ──
    c.setFont("HindSiliguri", 9)
    c.drawString(5, H - 118, "সেরা পণ্য:")

    y = H - 130
    for i, product in enumerate(report.top_products, 1):
        c.drawString(10, y, f"{i}. {product}")
        y -= 14

    c.line(5, y - 4, W - 5, y - 4)

    # ── Advice ──
    c.setFont("HindSiliguri", 9)
    c.drawCentredString(W / 2, y - 16, "AI বিশ্লেষণ শীঘ্রই আসছে \U0001f916")

    c.save()
    buffer.seek(0)
    return buffer