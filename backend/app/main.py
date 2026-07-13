"""
Real Estate Safe Checkout — Backend

A property listing + checkout API with a built-in KYC-gated payment
redirect flow and a link safety checker (reused phishing-detection
engine) so buyers can verify any payment link before clicking it.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import get_settings
from . import properties, checkout, link_check

settings = get_settings()

app = FastAPI(
    title="Real Estate Safe Checkout API",
    description="Property listings, KYC-gated checkout, and a phishing-link safety checker",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(properties.router)
app.include_router(checkout.router)
app.include_router(link_check.router)


@app.get("/health")
def health():
    return {"status": "ok"}
