from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.routers import campaigns, offers, references


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Adrobot — Keitaro advertising campaign management",
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(campaigns.router)
app.include_router(offers.router)
app.include_router(references.router)


@app.get("/")
def root():
    return {
        "message": "Adrobot API is running",
        "version": settings.APP_VERSION,
    }


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "application": settings.APP_NAME,
    }