# BanglaPosAI

A point-of-sale system for small shops in Bangladesh: sales, stock and profit in one place, with AI business insights written in Bangla.

**Live demo:** https://banglaposai-1.onrender.com/ (on the login page, press **"ডেমো দেখুন — Try the live demo"** to get your own demo shop with sample data; no sign-up needed)

**API docs:** https://banglaposai-1.onrender.com/docs

## Features

- **Sales and stock:** products with buying and selling prices, sales that update stock, PDF receipts.
- **Reports:** daily and custom-period reports (revenue, profit, best sellers), downloadable as PDF with proper Bangla text rendering.
- **AI insights:** a Groq-hosted LLM reads the report and gives short, practical advice in Bangla.
- **Subscriptions:** 30-day free trial, then renewal requests paid by bKash/Nagad that an admin approves.
- **Admin panel:** shop list, subscription extension, account disabling, renewal approvals and assisted password resets.
- **Demo mode:** every visitor gets a separate demo shop seeded with products and two weeks of sales; demo shops expire after 24 hours.

## Tech stack

- **Backend:** FastAPI (async), SQLAlchemy 2.0 with asyncpg, Pydantic, JWT auth
- **Database:** PostgreSQL (Supabase in production)
- **AI:** Groq API (`openai/gpt-oss-120b`)
- **PDF:** fpdf2 + uharfbuzz for Bangla shaping
- **Frontend:** plain HTML, CSS and JavaScript, served by FastAPI
- **Hosting:** Render

The code is layered as `api` (routes) → `services` (business rules) → `repositories` (database queries) → `models`.

## Run it locally

You need Python 3.12+ and PostgreSQL.

```bash
git clone https://github.com/shojebscodeplay/BanglaPosAI.git
cd BanglaPosAI
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env   # then set DATABASE_URL, SECRET_KEY and GROQ_API_KEY
createdb banglaposai   # the tables are created on first start

uvicorn app.main:app --reload
```

Open http://localhost:8000/. Every setting is documented in [.env.example](.env.example).

## Tests

The tests run against a separate PostgreSQL database whose name ends in `_test`:

```bash
createdb banglaposai_test
TEST_DATABASE_URL=postgresql://USER:PASSWORD@localhost/banglaposai_test pytest
```

## License

[MIT](LICENSE)
