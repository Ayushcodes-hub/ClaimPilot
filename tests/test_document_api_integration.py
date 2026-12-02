import hashlib
from pathlib import Path
import io

import pytest
import pymupdf

from docx import Document as WordDocument
from fastapi.testclient import TestClient
from PIL import Image
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.app.main import app
from backend.app.database.connection import Base, get_db, get_user_db
from backend.app.core.security import AuthenticatedUser, get_current_user
from backend.app.services import supabase_storage
from backend.app.core.config import settings
from backend.app.models.claim import Claim
from backend.app.models.document import Document
from backend.app.intelligence.ocr import extractor


@pytest.fixture
def database():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    TestingSession = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
    )
    session = TestingSession()

    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


TEST_USER_ID = "11111111-1111-4111-8111-111111111111"

FAKE_STORAGE_OBJECTS = {}


@pytest.fixture
def client(database, tmp_path, monkeypatch):
    upload_dir = tmp_path / "uploads"
    monkeypatch.setattr(settings, "UPLOAD_DIR", upload_dir)
    monkeypatch.setattr(settings, "MAX_UPLOAD_SIZE_MB", 15)
    FAKE_STORAGE_OBJECTS.clear()

    user = AuthenticatedUser(
        id=TEST_USER_ID,
        claims={"sub": TEST_USER_ID, "role": "authenticated"},
        access_token="test-access-token",
    )

    def override_get_db():
        yield database

    def override_get_user_db():
        yield database

    async def fake_upload_object(
        object_path, content, content_type, access_token
    ):
        assert access_token == "test-access-token"
        FAKE_STORAGE_OBJECTS[object_path] = {
            "content": content,
            "content_type": content_type,
        }

    async def fake_create_signed_url(
        object_path, access_token, expires_in=60
    ):
        assert access_token == "test-access-token"
        assert object_path in FAKE_STORAGE_OBJECTS
        return "https://storage.test/signed/" + object_path

    async def fake_delete_object(object_path, access_token):
        assert access_token == "test-access-token"
        FAKE_STORAGE_OBJECTS.pop(object_path, None)

    monkeypatch.setattr(
        supabase_storage, "upload_object", fake_upload_object
    )
    monkeypatch.setattr(
        supabase_storage, "create_signed_url", fake_create_signed_url
    )
    monkeypatch.setattr(
        supabase_storage, "delete_object", fake_delete_object
    )

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_user_db] = override_get_user_db
    app.dependency_overrides[get_current_user] = lambda: user

    test_client = TestClient(app)

    try:
        yield test_client
    finally:
        app.dependency_overrides.pop(get_db, None)
        app.dependency_overrides.pop(get_user_db, None)
        app.dependency_overrides.pop(get_current_user, None)
        FAKE_STORAGE_OBJECTS.clear()


@pytest.fixture
def claim(database):
    item = Claim(
        owner_id=TEST_USER_ID,
        claim_number="CP-DOC-TEST-001",
        claimant_name="Integration Test Claimant",
        insurance_type="health",
        claimed_amount=25000,
        description="Integration testing document upload.",
        status="submitted",
        risk_score=0,
        risk_level="low",
        risk_reasons=[],
    )
    database.add(item)
    database.commit()
    database.refresh(item)
    return item


def make_pdf(text="Insurance claim document with sufficient native text for extraction."):
    pdf = pymupdf.open()
    page = pdf.new_page()
    page.insert_textbox(
        pymupdf.Rect(50, 50, 550, 750),
        text,
        fontsize=11,
    )
    result = pdf.tobytes()
    pdf.close()
    return result


def make_docx():
    document = WordDocument()
    document.add_heading("Insurance Claim", level=1)
    document.add_paragraph(
        "Policy Number: POL123456. Claim Amount: INR 25000."
    )
    table = document.add_table(rows=1, cols=2)
    table.rows[0].cells[0].text = "Claimant"
    table.rows[0].cells[1].text = "Integration Test"
    buffer = io.BytesIO()
    document.save(buffer)
    return buffer.getvalue()


def test_pdf_upload_persistence_retrieval_and_hash(client, database, claim):
    content = make_pdf()

    response = client.post(
        "/api/documents/upload",
        files={"file": ("claim.pdf", content, "application/pdf")},
        data={"claim_id": str(claim.id)},
    )

    assert response.status_code == 200, response.text
    payload = response.json()
    assert payload["success"] is True
    assert payload["claim_id"] == claim.id
    assert payload["processing_status"] == "completed"
    assert payload["human_verification_required"] is True
    assert payload["sha256"] == hashlib.sha256(content).hexdigest()

    record = database.query(Document).filter_by(
        id=payload["document_id"]
    ).first()
    assert record is not None
    assert record.stored_path in FAKE_STORAGE_OBJECTS
    assert FAKE_STORAGE_OBJECTS[record.stored_path]["content"] == content
    assert record.file_size == len(content)

    get_response = client.get(
        f"/api/documents/{payload['document_id']}"
    )
    assert get_response.status_code == 200
    assert get_response.json()["sha256"] == payload["sha256"]

    list_response = client.get(
        f"/api/documents/claim/{claim.id}"
    )
    assert list_response.status_code == 200
    assert list_response.json()["total_documents"] == 1


def test_docx_upload_extracts_paragraphs_and_tables(client, database, claim):
    content = make_docx()

    response = client.post(
        "/api/documents/upload",
        files={
            "file": (
                "claim.docx",
                content,
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
        data={"claim_id": str(claim.id)},
    )

    assert response.status_code == 200, response.text
    payload = response.json()
    text = payload["document"]["text"]

    assert "Policy Number" in text
    assert "Claimant" in text
    assert "Integration Test" in text
    assert payload["processing_status"] == "completed"

    record = database.query(Document).filter_by(
        id=payload["document_id"]
    ).first()
    assert record is not None
    assert record.stored_path in FAKE_STORAGE_OBJECTS


def test_image_ocr_unavailable_is_persisted_for_review(
    client, database, monkeypatch
):
    buffer = io.BytesIO()
    Image.new("RGB", (400, 200), "white").save(buffer, format="PNG")
    content = buffer.getvalue()

    def unavailable(_image):
        raise RuntimeError("Tesseract unavailable")

    monkeypatch.setattr(extractor, "_run_ocr", unavailable)

    response = client.post(
        "/api/documents/upload",
        files={"file": ("scan.png", content, "image/png")},
    )

    assert response.status_code == 200, response.text
    payload = response.json()

    assert payload["processing_status"] == "needs_review"
    assert payload["document"]["ocr_unavailable"] is True
    assert payload["document"]["requires_ocr"] is True
    assert payload["human_verification_required"] is True

    record = database.query(Document).filter_by(
        id=payload["document_id"]
    ).first()
    assert record is not None
    assert record.processing_status == "needs_review"
    assert record.stored_path in FAKE_STORAGE_OBJECTS


def test_unsupported_extension_is_rejected_without_file(client, tmp_path):
    response = client.post(
        "/api/documents/upload",
        files={"file": ("claim.txt", b"plain text", "text/plain")},
    )

    assert response.status_code == 400
    assert list(tmp_path.rglob("*")) == []


def test_invalid_pdf_signature_is_rejected_and_cleaned(client, database, tmp_path):
    response = client.post(
        "/api/documents/upload",
        files={"file": ("fake.pdf", b"not a real PDF", "application/pdf")},
    )

    assert response.status_code == 422
    assert database.query(Document).count() == 0
    assert not list((tmp_path / "uploads").glob("*"))


def test_invalid_docx_structure_is_rejected_and_cleaned(
    client, database, tmp_path
):
    buffer = io.BytesIO()
    import zipfile

    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("random.txt", "not a Word document")

    response = client.post(
        "/api/documents/upload",
        files={
            "file": (
                "fake.docx",
                buffer.getvalue(),
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
    )

    assert response.status_code == 422
    assert database.query(Document).count() == 0
    assert not list((tmp_path / "uploads").glob("*"))


def test_empty_upload_is_rejected(client, database, tmp_path):
    response = client.post(
        "/api/documents/upload",
        files={"file": ("empty.pdf", b"", "application/pdf")},
    )

    assert response.status_code == 400
    assert database.query(Document).count() == 0
    assert not list((tmp_path / "uploads").glob("*"))


def test_missing_claim_association_returns_404(client, database, tmp_path):
    response = client.post(
        "/api/documents/upload",
        files={
            "file": (
                "claim.pdf",
                make_pdf(),
                "application/pdf",
            )
        },
        data={"claim_id": "999999"},
    )

    assert response.status_code == 404
    assert database.query(Document).count() == 0
    assert not list((tmp_path / "uploads").glob("*"))


def test_oversized_upload_is_rejected_and_cleaned(
    client, database, tmp_path, monkeypatch
):
    monkeypatch.setattr(settings, "MAX_UPLOAD_SIZE_MB", 0.0005)
    content = make_pdf("Large test " * 1000)

    response = client.post(
        "/api/documents/upload",
        files={"file": ("large.pdf", content, "application/pdf")},
    )

    assert response.status_code == 413
    assert database.query(Document).count() == 0
    assert not list((tmp_path / "uploads").glob("*"))


def test_database_commit_failure_removes_uncommitted_file(
    client, database, tmp_path
):
    def fail_commit(_session):
        raise RuntimeError("Simulated database commit failure")

    event.listen(database, "before_commit", fail_commit)

    try:
        response = client.post(
            "/api/documents/upload",
            files={
                "file": (
                    "commit-failure.pdf",
                    make_pdf(),
                    "application/pdf",
                )
            },
        )
    finally:
        event.remove(database, "before_commit", fail_commit)

    assert response.status_code == 503
    assert database.query(Document).count() == 0
    assert FAKE_STORAGE_OBJECTS == {}
    assert not list((tmp_path / "uploads").glob("*"))


def test_document_download_returns_short_lived_signed_url(client, database):
    item = Document(
        id="a" * 32,
        owner_id=TEST_USER_ID,
        claim_id=None,
        original_filename="private.pdf",
        stored_filename="private.pdf",
        stored_path=f"{TEST_USER_ID}/unassigned/private.pdf",
        mime_type="application/pdf",
        file_extension=".pdf",
        file_size=10,
        sha256="b" * 64,
        processing_status="completed",
        extraction_result={},
    )
    database.add(item)
    database.commit()

    FAKE_STORAGE_OBJECTS[item.stored_path] = {"content": b"%PDF-test", "content_type": "application/pdf"}
    response = client.get(f"/api/documents/download/{item.id}")

    assert response.status_code == 200, response.text
    assert response.json()["expires_in"] == 60
    assert response.json()["signed_url"].startswith("https://storage.test/signed/")


def test_unknown_document_returns_404(client):
    response = client.get("/api/documents/does-not-exist")
    assert response.status_code == 404


def test_unknown_claim_document_list_returns_404(client):
    response = client.get("/api/documents/claim/999999")
    assert response.status_code == 404
