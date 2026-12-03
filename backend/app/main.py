from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import func, text
from sqlalchemy.orm import Session

from backend.app.core.config import settings
from backend.app.core.security import get_current_user
from backend.app.database.connection import (
    init_db,
    engine,
    parsed_url,
    get_user_db,
)
from backend.app.models.claim import Claim

from backend.app.api.claims import router as claims_router
from backend.app.api.documents import router as documents_router
from backend.app.api.ai import router as ai_router
from backend.app.api.semantic import router as semantic_router
from backend.app.api.agentic import router as agentic_router
from backend.app.api.reviews import router as reviews_router
from backend.app.api.copilot import router as copilot_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # SQLite is retained for local development and tests.
    # Supabase PostgreSQL schema is managed only through reviewed migrations.
    if parsed_url.get_backend_name() == "sqlite":
        init_db()
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Insurance Claims Intelligence Platform",
    debug=settings.DEBUG,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "Accept"],
)

app.include_router(claims_router)
app.include_router(documents_router)
app.include_router(ai_router)
app.include_router(semantic_router)
app.include_router(agentic_router)
app.include_router(reviews_router)
app.include_router(copilot_router)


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

    supabase_configured = bool(
        settings.SUPABASE_URL
        and settings.SUPABASE_PUBLISHABLE_KEY
    )

    return {
        "status": (
            "healthy" if database_status == "connected" else "degraded"
        ),
        "backend": "online",
        "database": database_status,
        "groq": (
            "configured" if settings.GROQ_API_KEY else "awaiting_api_key"
        ),
        "document_storage": (
            "supabase_private"
            if supabase_configured
            else "not_configured"
        ),
        "supabase": (
            "configured" if supabase_configured else "not_configured"
        ),
    }


@app.get("/api/auth/me")
def auth_me(current_user=Depends(get_current_user)):
    """Return the identity established by the verified Supabase JWT."""
    return {
        "authenticated": True,
        "user": {
            "id": current_user.id,
            "email": current_user.claims.get("email"),
            "role": current_user.claims.get("role"),
        },
    }


@app.get("/api/dashboard")
def dashboard(
    current_user=Depends(get_current_user),
    db: Session = Depends(get_user_db),
):
    owner_filter = Claim.owner_id == current_user.id

    total = (
        db.query(func.count(Claim.id))
        .filter(owner_filter)
        .scalar() or 0
    )

    pending = (
        db.query(func.count(Claim.id))
        .filter(owner_filter, Claim.status == "pending_review")
        .scalar() or 0
    )

    flagged = (
        db.query(func.count(Claim.id))
        .filter(
            owner_filter,
            Claim.risk_level.in_(["high", "critical"]),
        )
        .scalar() or 0
    )

    processed = (
        db.query(func.count(Claim.id))
        .filter(owner_filter, Claim.status == "closed")
        .scalar() or 0
    )

    total_value = (
        db.query(func.coalesce(func.sum(Claim.claimed_amount), 0))
        .filter(owner_filter)
        .scalar() or 0
    )

    return {
        "total_claims": total,
        "pending_reviews": pending,
        "flagged_claims": flagged,
        "processed_claims": processed,
        "total_claim_value": float(total_value),
    }

