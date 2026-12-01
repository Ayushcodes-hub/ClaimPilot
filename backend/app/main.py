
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

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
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
    from backend.app.database.connection import SessionLocal
    from backend.app.models.claim import Claim

    db = SessionLocal()
    try:
        claims = db.query(Claim).all()

        return {
            "total_claims": len(claims),
            "pending_reviews": sum(
                c.status == "pending_review" for c in claims
            ),
            "flagged_claims": sum(
                c.risk_level in ["high", "critical"] for c in claims
            ),
            "processed_claims": sum(
                c.status == "closed" for c in claims
            ),
            "total_claim_value": sum(
                c.claimed_amount or 0 for c in claims
            )
        }
    finally:
        db.close()

from backend.app.api.semantic import router as semantic_router
app.include_router(semantic_router)

