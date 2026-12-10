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
from fastapi.responses import FileResponse, Response, PlainTextResponse
import os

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


@app.api_route("/", methods=["GET", "HEAD"])
async def root():
    return {"app": "BanglaPosAI", "status": "চালু আছে ✅"}
  
@app.get("/google58e0922136d94583.html")
async def google_verify():
    file_path = os.path.join(os.path.dirname(__file__), "google58e0922136d94583.html")
    return FileResponse(file_path)
@app.get("/health")
async def health():
    return {"status": "healthy"}


@app.get("/sitemap.xml")
async def sitemap():
    content = """<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url>
    <loc>https://banglaposai-1.onrender.com/frontend/register.html</loc>
    <priority>1.0</priority>
  </url>
  <url>
    <loc>https://banglaposai-1.onrender.com/frontend/login.html</loc>
    <priority>0.9</priority>
  </url>
  <url>
    <loc>https://banglaposai-1.onrender.com/frontend/dashboard.html</loc>
    <priority>0.8</priority>
  </url>
  <url>
    <loc>https://banglaposai-1.onrender.com/frontend/new-sale.html</loc>
    <priority>0.8</priority>
  </url>
  <url>
    <loc>https://banglaposai-1.onrender.com/frontend/products.html</loc>
    <priority>0.8</priority>
  </url>
  <url>
    <loc>https://banglaposai-1.onrender.com/frontend/reports.html</loc>
    <priority>0.8</priority>
  </url>
  <url>
    <loc>https://banglaposai-1.onrender.com/frontend/sales.html</loc>
    <priority>0.8</priority>
  </url>
</urlset>"""
    return Response(content=content, media_type="application/xml")
@app.get("/robots.txt", response_class=PlainTextResponse)
async def robots():
    return """User-agent: *
Allow: /
Sitemap: https://banglaposai-1.onrender.com/sitemap.xml"""