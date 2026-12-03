
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.core.config import settings
from backend.app.database.connection import init_db
from backend.app.api.claims import router as claims_router
from backend.app.api.documents import router as documents_router
from backend.app.api.ai import router as ai_router

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Deep Learning Insurance Claims Intelligence Platform"
)

cors_origins = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS",
        "http://localhost:5173",
    ).split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "Accept"],
)

@app.on_event("startup")
def startup():
    init_db()

app.include_router(claims_router)
app.include_router(documents_router)
app.include_router(ai_router)

@app.get("/")
def root():
    return {
        "application": "ClaimPilot",
        "status": "operational",
        "version": settings.APP_VERSION
    }

@app.get("/api/health")
def health():
    return {
        "status": "healthy",
        "backend": "online",
        "database": "initialized",
        "deep_learning": "pretrained_embedding_model_available",
        "groq": "configured" if settings.GROQ_API_KEY else "awaiting_api_key",
        "supabase": "awaiting_configuration"
    }

@app.get("/api/dashboard")
def dashboard():
    from sqlalchemy import func
    from backend.app.database.connection import SessionLocal
    from backend.app.models.claim import Claim

    db = SessionLocal()
    try:
        total = db.query(func.count(Claim.id)).scalar() or 0

        pending = (
            db.query(func.count(Claim.id))
            .filter(Claim.status == "pending_review")
            .scalar() or 0
        )

        flagged = (
            db.query(func.count(Claim.id))
            .filter(Claim.risk_level.in_(["high", "critical"]))
            .scalar() or 0
        )

        processed = (
            db.query(func.count(Claim.id))
            .filter(Claim.status == "closed")
            .scalar() or 0
        )

        total_value = (
            db.query(func.coalesce(func.sum(Claim.claimed_amount), 0))
            .scalar() or 0
        )

        return {
            "total_claims": int(total),
            "pending_reviews": int(pending),
            "flagged_claims": int(flagged),
            "processed_claims": int(processed),
            "total_claim_value": float(total_value),
        }
    finally:
        db.close()


from backend.app.api.semantic import router as semantic_router
app.include_router(semantic_router)

