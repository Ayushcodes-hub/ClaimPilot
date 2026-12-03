
import os
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[3]

load_dotenv(ROOT / ".env")

class Settings:
    APP_NAME = os.getenv("APP_NAME", "ClaimPilot")
    APP_VERSION = os.getenv("APP_VERSION", "1.0.0")
    DEBUG = os.getenv("DEBUG", "false").lower() == "true"

    DATABASE_URL = os.getenv("DATABASE_URL", "")

    SUPABASE_URL = os.getenv("SUPABASE_URL", "")
    SUPABASE_PUBLISHABLE_KEY = os.getenv(
        "SUPABASE_PUBLISHABLE_KEY", ""
    )
    SUPABASE_SECRET_KEY = os.getenv("SUPABASE_SECRET_KEY", "")

    GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
    GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")

    UPLOAD_DIR = ROOT / os.getenv(
        "UPLOAD_DIR", "backend/uploads"
    )

    MAX_UPLOAD_SIZE_MB = int(
        os.getenv("MAX_UPLOAD_SIZE_MB", "15")
    )

settings = Settings()
