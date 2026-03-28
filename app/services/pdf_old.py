# from reportlab.pdfgen import canvas
# from reportlab.lib.units import mm
# from reportlab.pdfbase import pdfmetrics
# from reportlab.pdfbase.ttfonts import TTFont
# from reportlab.pdfbase.pdfmetrics import stringWidth
# from io import BytesIO
# import os

# # ── Font Setup ──
# BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# FONT_PATH = os.path.join(BASE_DIR, "fonts", "NotoSansBengali-Regular.ttf")

# pdfmetrics.registerFont(TTFont("Bangla", FONT_PATH))


# # ── Smart Bengali Wrap ──
# def wrap_text(text, font, size, max_width):
#     words = text.split()
#     lines = []
#     current = ""

#     for word in words:
#         test = current + (" " if current else "") + word
#         if stringWidth(test, font, size) <= max_width:
#             current = test
#         else:
#             if current:
#                 lines.append(current)
#             current = word

#     if current:
#         lines.append(current)

#     return lines


# # ── Receipt ──
# def generate_receipt(sale, owner_name, shop_name):
#     buffer = BytesIO()

#     W = 80 * mm
#     LEFT = 8

#     base_height = 150 * mm
#     item_height = len(sale.items) * 14 * mm
#     H = base_height + item_height

#     c = canvas.Canvas(buffer, pagesize=(W, H))

#     # Header
#     c.setFont("Bangla", 14)
#     c.drawCentredString(W / 2, H - 20, shop_name)

#     c.setFont("Bangla", 9)
#     c.drawCentredString(W / 2, H - 34, f"মালিক: {owner_name}")

#     c.line(LEFT, H - 42, W - LEFT, H - 42)

#     # Info
#     c.setFont("Bangla", 9)
#     c.drawString(LEFT, H - 56, f"রসিদ নং: #{sale.id}")
#     c.drawString(LEFT, H - 70, f"তারিখ: {sale.created_at.strftime('%d/%m/%Y %H:%M')}")

#     c.line(LEFT, H - 78, W - LEFT, H - 78)

#     # Columns (FIXED POSITION ✅)
#     c.setFont("Bangla", 9)
#     c.drawString(LEFT, H - 90, "পণ্য")
#     c.drawString(90, H - 90, "পরিমাণ")
#     c.drawString(130, H - 90, "মূল্য")

#     c.line(LEFT, H - 96, W - LEFT, H - 96)

#     # Items
#     y = H - 110
#     for item in sale.items:
#         c.drawString(LEFT, y, item.product.name[:15])
#         c.drawString(90, y, str(item.quantity))
#         c.drawString(130, y, f"\u09f3{float(item.unit_price) * item.quantity:.0f}")
#         y -= 16

#     # Total
#     c.line(LEFT, y - 4, W - LEFT, y - 4)

#     c.setFont("Bangla", 10)
#     c.drawString(80, y - 18, "মোট:")
#     c.drawString(130, y - 18, f"\u09f3{float(sale.total_amount):.0f}")

#     # Footer
#     c.line(LEFT, y - 26, W - LEFT, y - 26)
#     c.setFont("Bangla", 9)
#     c.drawCentredString(W / 2, y - 40, "ধন্যবাদ! আবার আসবেন")

#     c.save()
#     buffer.seek(0)
#     return buffer


# # ── Report (Shared Logic) ──
# def draw_report(c, report, W, H, shop_name, owner_name, title):
#     LEFT = 8

#     c.setFont("Bangla", 14)
#     c.drawCentredString(W / 2, H - 20, shop_name)

#     c.setFont("Bangla", 9)
#     c.drawCentredString(W / 2, H - 34, f"মালিক: {owner_name}")

#     c.line(LEFT, H - 42, W - LEFT, H - 42)

#     # Title
#     c.setFont("Bangla", 10)
#     c.drawCentredString(W / 2, H - 56, title)

#     c.line(LEFT, H - 64, W - LEFT, H - 64)

#     # Summary
#     c.setFont("Bangla", 9)
#     c.drawString(LEFT, H - 78, f"মোট লেনদেন: {report.total_sales} টি")
#     c.drawString(LEFT, H - 92, f"মোট আয়: \u09f3{report.total_revenue:.0f}")
#     c.drawString(LEFT, H - 106, f"মোট লাভ: \u09f3{report.total_profit:.0f}")

#     c.line(LEFT, H - 114, W - LEFT, H - 114)

#     # Products
#     c.drawString(LEFT, H - 128, "সেরা পণ্য:")

#     y = H - 142
#     for i, p in enumerate(report.top_products, 1):
#         c.drawString(LEFT + 5, y, f"• {p}")
#         y -= 16

#     c.line(LEFT, y - 4, W - LEFT, y - 4)

#     # AI Insight
#     c.drawString(LEFT, y - 18, "AI বিশ্লেষণ:")

#     y -= 32

#     lines = wrap_text(report.ai_insight, "Bangla", 9, W - 16)

#     for line in lines:
#         c.drawString(LEFT, y, line)
#         y -= 16


# # ── Custom Report ──
# def generate_custom_period_report_pdf(report, shop_name, owner_name):
#     buffer = BytesIO()

#     W = 80 * mm
#     H = 200 * mm + len(report.top_products) * 12 * mm

#     c = canvas.Canvas(buffer, pagesize=(W, H))

#     title = f"রিপোর্ট — {report.start_date} থেকে {report.end_date}"
#     draw_report(c, report, W, H, shop_name, owner_name, title)

#     c.save()
#     buffer.seek(0)
#     return buffer


# # ── Daily Report ──
# def generate_daily_report_pdf(report, shop_name, owner_name):
#     buffer = BytesIO()

#     W = 80 * mm
#     H = 180 * mm + len(report.top_products) * 12 * mm

#     c = canvas.Canvas(buffer, pagesize=(W, H))

#     title = f"দৈনিক রিপোর্ট — {report.date}"
#     draw_report(c, report, W, H, shop_name, owner_name, title)

#     c.save()
#     buffer.seek(0)
#     return buffer