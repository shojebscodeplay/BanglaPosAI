# BanglaPosAI — Learning Journal
> Ctrl+Shift+V = Preview mode

---

## ১৮ মার্চ ২০২৬

### ✅ আজকে যা করলাম:
1. Clean Architecture based project setup করলাম
2. uv দিয়ে project manage করা শিখলাম
3. Core files লিখলাম — config.py, exceptions.py, security.py, database.py
4. FastAPI server সফলভাবে চালু করলাম

---

### 📚 যা শিখলাম:

**1. app/ folder**
পুরো project এর সব code এখানে থাকবে। 
প্রতিটা sub-folder এ `__init__.py` থাকে — 
যাতে Python সেটাকে package হিসেবে চিনতে পারে।

**2. core/config.py**
App এর সব secret এক জায়গায়।
Database URL, JWT key, settings — সব `.env` থেকে পড়ে।
`settings.DATABASE_URL` লিখলেই যেকোনো জায়গা থেকে পাওয়া যায়।

**3. core/exceptions.py**
Custom error handling system।
কোনো সমস্যা হলে বাংলায় message + HTTP status code দেয়।
যেমন — subscription শেষ হলে, login না করলে, কিছু না পেলে।

**4. core/security.py**
দুইটা কাজ করে —
- Password hashing: "1234" → "$2b$12$xyz..." (একমুখী, ফেরত আসে না)
- JWT Token: Login হলে digital পরিচয়পত্র দেয়, প্রতিটা request এ পাঠাতে হয়

**5. database.py**
PostgreSQL এর সাথে connection।
প্রতিটা request এ session খোলে, কাজ হলে commit, error হলে rollback।

---

### ⚠️ যেখানে আটকেছিলাম:
- `app.main` import error হয়েছিল
- কারণ: root এ `main.py` ছিল, `app/` folder এ ছিল না
- সমাধান: `app/main.py` তে নিয়ে গেলাম

---

### 🎯 কাল কী করব:
- User Model বানাবো
- PostgreSQL connection test করবো
- Register endpoint বানাবো

![alt text](image.png)
নতুন feature মানেই:

Model → Schema → Repository → Service → Router
## ১৯ মার্চ ২০২৬ — Day 3

### ✅ আজকে যা করলাম:
1. models/product.py — DB table
2. schemas/product.py — request/response
3. repositories/product.py — DB queries
4. services/product.py — business logic
5. api/products.py — endpoints
6. Product add, list — কাজ করছে

### 📚 যা শিখলাম:
- Model vs Schema এর পার্থক্য
- Repository শুধু DB query করে
- Service business logic রাখে
- is_active দিয়ে soft delete

### 🎯 কাল কী করব:
- Sales Module বানাবো

# Bangla PDF Font Fix — BanglaPosAI

## সমস্যা
ReportLab, WeasyPrint, xhtml2pdf দিয়ে Bangla যুক্তাক্ষর 
ভেঙে যাচ্ছিল। Windows এ GTK dependency error আসছিল।

## সমাধান
**fpdf2 + uharfbuzz** ব্যবহার করা হয়েছে।

### কেন এই combination?
- `fpdf2` — Indic script support আছে, Windows এ 
  extra dependency ছাড়াই কাজ করে
- `uharfbuzz` — HarfBuzz text shaping engine এর 
  Python binding, যুক্তাক্ষর সঠিকভাবে render করে
- `set_text_shaping(True)` — এই একটা line দিলেই 
  Bangla সুন্দরভাবে আসে

### Install
```bash
uv add fpdf2
uv add uharfbuzz==0.39.0
```

### Font
- **Kalpurush** font ব্যবহার করা হয়েছে
- Download: https://omicronlab.com/bangla-fonts.html
- Location: `app/fonts/kalpurush.ttf`

### Key Code Pattern
```python
from fpdf import FPDF

class PDF(FPDF):
    def __init__(self):
        super().__init__()
        self.add_font("Kalpurush", fname=FONT_PATH)
        self.set_font("Kalpurush", size=10)

pdf = PDF()
pdf.add_page(format=(80, 250))
pdf.set_text_shaping(True)  # এই line টাই magic
```

### যা কাজ করেনি
| Library | সমস্যা |
|---|---|
| ReportLab | যুক্তাক্ষর ভাঙে |
| WeasyPrint | Windows এ GTK error |
| xhtml2pdf | Font path temp folder error |
| fpdf2 (uharfbuzz ছাড়া) | HarfBuzz not found error |