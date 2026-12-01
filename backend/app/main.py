from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from sqlalchemy import func, case, text

from backend.app.core.config import settings
from backend.app.database.connection import (
    init_db,
    engine,
    SessionLocal,
)

from backend.app.models.claim import Claim

from backend.app.api.claims import router as claims_router
from backend.app.api.documents import router as documents_router
from backend.app.api.ai import router as ai_router
from backend.app.api.semantic import router as semantic_router


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Insurance Claims Intelligence Platform",
    debug=settings.DEBUG,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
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
app.include_router(semantic_router)


@app.get("/")
def root():
    return {
        "application": "ClaimPilot",
        "status": "operational",
        "version": settings.APP_VERSION,
    }


@app.get("/api/health")
def health():
    database_status = "connected"

    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except Exception:
        database_status = "unavailable"

    return {
        "status": (
            "healthy"
            if database_status == "connected"
            else "degraded"
        ),
        "backend": "online",
        "database": database_status,
        "groq": (
            "configured"
            if settings.GROQ_API_KEY
            else "awaiting_api_key"
        ),
        "document_storage": "local",
        "supabase": "deferred",
    }


@app.get("/api/dashboard")
def dashboard():
    db = SessionLocal()

    try:
        total = (
            db.query(func.count(Claim.id)).scalar() or 0
        )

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
            db.query(
                func.coalesce(func.sum(Claim.claimed_amount), 0)
            ).scalar() or 0
        )

        return {
            "total_claims": total,
            "pending_reviews": pending,
            "flagged_claims": flagged,
            "processed_claims": processed,
            "total_claim_value": float(total_value),
        }

    finally:
        db.close()
