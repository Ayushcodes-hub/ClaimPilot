from pathlib import Path

from sqlalchemy import create_engine, inspect, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker, DeclarativeBase

from backend.app.core.config import settings


class Base(DeclarativeBase):
    pass


DATABASE_URL = (
    settings.DATABASE_URL
    or "sqlite:///./data/claimpilot.db"
)

parsed_url = make_url(DATABASE_URL)

if parsed_url.get_backend_name() == "sqlite":
    database_path = parsed_url.database

    if database_path and database_path != ":memory:":
        Path(database_path).expanduser().resolve().parent.mkdir(
            parents=True,
            exist_ok=True,
        )

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    connect_args=(
        {"check_same_thread": False}
        if parsed_url.get_backend_name() == "sqlite"
        else {}
    ),
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


def init_db():
    # Import models before create_all so their tables are registered.
    from backend.app.models.claim import Claim
    from backend.app.models.document import Document

    Base.metadata.create_all(bind=engine)

    # Preserve existing installations: only add missing columns.
    columns = {
        column["name"]
        for column in inspect(engine).get_columns("claims")
    }

    if "motor_details" not in columns:
        with engine.begin() as connection:
            connection.execute(
                text(
                    "ALTER TABLE claims ADD COLUMN motor_details JSON"
                )
            )

    return True
