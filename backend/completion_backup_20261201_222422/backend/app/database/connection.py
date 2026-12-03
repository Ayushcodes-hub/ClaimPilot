from sqlalchemy import (
    create_engine,
    inspect,
    text
)

from sqlalchemy.orm import (
    sessionmaker,
    DeclarativeBase
)

from backend.app.core.config import settings


class Base(DeclarativeBase):
    pass


DATABASE_URL = (
    settings.DATABASE_URL
    or "sqlite:///./data/claimpilot.db"
)


engine = create_engine(
    DATABASE_URL,
    connect_args=(
        {"check_same_thread": False}
        if DATABASE_URL.startswith("sqlite")
        else {}
    )
)


SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


def get_db():

    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()


def init_db():

    from backend.app.models.claim import Claim

    Base.metadata.create_all(bind=engine)

    # Additive migration for existing installations.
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
