from fastapi import FastAPI
from app.database import engine, Base
from app import models  # noqa: F401 — registers all tables for create_all
from app.api.auth import router as auth_router
from app.api.sales import router as sales_router
from app.api.products import router as product_router
from app.api.reports import router as report_router
from app.api.subscription import router as subscription_router
from app.api.admin import router as admin_router
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, Response, PlainTextResponse, HTMLResponse
from app.core.config import settings
import os
from pathlib import Path

app = FastAPI(
    title="BanglaPosAI",
    description="বাংলাদেশের প্রথম AI-powered POS system",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,  # auth uses Bearer tokens, not cookies
    allow_methods=["*"],
    allow_headers=["*"],
)
@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

app.include_router(auth_router)
app.include_router(product_router)
app.include_router(sales_router)
app.include_router(report_router)
app.include_router(subscription_router)
app.include_router(admin_router)
app.mount("/frontend", StaticFiles(directory="frontend"), name="frontend")


@app.middleware("http")
async def revalidate_frontend(request, call_next):
    response = await call_next(request)
    # Without this, browsers guess a cache time and keep serving an old app.js
    # after a deploy. "no-cache" = always check; unchanged files return a quick 304.
    if request.url.path.startswith("/frontend/"):
        response.headers["Cache-Control"] = "no-cache"
    return response


# Home page: Google reads the site's name from here (results show "BanglaPosAI",
# not "Render"), and visitors get links instead of JSON. HEAD is for uptime pingers.
_HOME = Path(__file__).with_name("home.html").read_text(encoding="utf-8").replace("{SITE_URL}", settings.SITE_URL)


@app.api_route("/", methods=["GET", "HEAD"], response_class=HTMLResponse)
async def root():
    return _HOME
  
@app.get("/google58e0922136d94583.html")
async def google_verify():
    file_path = os.path.join(os.path.dirname(__file__), "google58e0922136d94583.html")
    return FileResponse(file_path)
@app.get("/health")
async def health():
    return {"status": "healthy"}


# Only public pages. The rest need a login, carry <meta name="robots" content="noindex">
# and stay out of Google.
PUBLIC_PAGES = [("/", "1.0"), ("/frontend/register.html", "0.9"), ("/frontend/login.html", "0.9")]


@app.get("/sitemap.xml")
async def sitemap():
    urls = "".join(f"""
  <url>
    <loc>{settings.SITE_URL}{path}</loc>
    <priority>{priority}</priority>
  </url>""" for path, priority in PUBLIC_PAGES)
    content = f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}
</urlset>"""
    return Response(content=content, media_type="application/xml")


@app.get("/robots.txt", response_class=PlainTextResponse)
async def robots():
    # /api/ is JSON for the app itself (mostly 401 without a login), nothing to index.
    return f"""User-agent: *
Allow: /
Disallow: /api/
Sitemap: {settings.SITE_URL}/sitemap.xml"""