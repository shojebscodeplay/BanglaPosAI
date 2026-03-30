from fastapi import FastAPI
from app.database import engine, Base
from app.models import user
from app.api.auth import router as auth_router
from app.api.sales import router as sales_router
from app.api.products import router as product_router
from app.api.reports import router as report_router
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
import os


app = FastAPI(
    title="BanglaPosAI",
    description="বাংলাদেশের প্রথম AI-powered POS system",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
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
app.mount("/frontend", StaticFiles(directory="frontend"), name="frontend")


@app.get("/")
async def root():
    return {
        "app": "BanglaPosAI",
        "status": "চালু আছে ✅",
        "version": "1.0.0"
    }
@app.get("/google58e0922136d94583.html")
async def google_verify():
    file_path = os.path.join(os.path.dirname(__file__), "google58e0922136d94583.html")
    return FileResponse(file_path)
@app.get("/health")
async def health():
    return {"status": "healthy"}