import json
from pathlib import Path

from fastapi import Depends
from sqlalchemy import create_engine, inspect, text, event
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker, DeclarativeBase

from backend.app.core.config import settings
from backend.app.core.security import get_current_user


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


def get_user_db(
    current_user=Depends(get_current_user),
    db=Depends(get_db),
):
    """
    Provide a database session whose transactions execute as the
    Supabase authenticated role with the verified user's JWT claims.

    RLS context is reapplied after every transaction begins, including
    transactions opened after a route commits and refreshes an object.
    """

    if parsed_url.get_backend_name() != "postgresql":
        raise RuntimeError(
            "Authenticated RLS database sessions require PostgreSQL."
        )

    claims_json = json.dumps(
        current_user.claims,
        separators=(",", ":"),
    )

    def apply_rls_context(session, transaction, connection):
        connection.exec_driver_sql(
            "SET LOCAL ROLE authenticated"
        )

        connection.execute(
            text(
                "SELECT set_config("
                "'request.jwt.claims', :claims, true"
                ")"
            ),
            {"claims": claims_json},
        )

    event.listen(db, "after_begin", apply_rls_context)

    try:
        yield db
    finally:
        try:
            db.rollback()
        finally:
            event.remove(db, "after_begin", apply_rls_context)


def init_db():
    # Import models before create_all so their tables are registered.
    from backend.app.models.claim import Claim
    from backend.app.models.document import Document
    from backend.app.models.human_review import HumanReview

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
