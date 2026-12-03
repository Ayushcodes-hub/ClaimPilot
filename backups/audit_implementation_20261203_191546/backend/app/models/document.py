from sqlalchemy import (
    Column,
    String,
    Integer,
    ForeignKey,
    DateTime,
    JSON,
    Index,
    Uuid,
)
from sqlalchemy.sql import func

from backend.app.database.connection import Base


class Document(Base):
    __tablename__ = "documents"

    id = Column(String(32), primary_key=True, index=True)

    owner_id = Column(
        Uuid(as_uuid=False),
        nullable=False,
        index=True,
    )

    claim_id = Column(
        Integer,
        ForeignKey("claims.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    original_filename = Column(String(255), nullable=False)
    stored_filename = Column(String(255), nullable=False)
    stored_path = Column(String(1000), nullable=False)

    mime_type = Column(String(100), nullable=False)
    file_extension = Column(String(10), nullable=False)
    file_size = Column(Integer, nullable=False)
    sha256 = Column(String(64), nullable=False, index=True)

    processing_status = Column(
        String(40),
        nullable=False,
        default="needs_review",
    )

    classification_category = Column(String(50), nullable=True)
    extraction_result = Column(JSON, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    __table_args__ = (
        Index("ix_documents_claim_created", "claim_id", "created_at"),
    )
