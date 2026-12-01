import hashlib
import uuid
import zipfile

from pathlib import Path

from fastapi import (
    APIRouter,
    UploadFile,
    File,
    HTTPException,
    Depends,
    Form,
)

from sqlalchemy.orm import Session

from backend.app.core.config import settings
from backend.app.database.connection import get_db
from backend.app.models.claim import Claim
from backend.app.models.document import Document

from backend.app.intelligence.ocr.extractor import extract_document_text
from backend.app.intelligence.extraction.insurance_extractor import (
    extract_insurance_information,
)
from backend.app.intelligence.classification.classifier import (
    classify_document_text,
)


router = APIRouter(
    prefix="/api/documents",
    tags=["Document Intelligence"],
)

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".png", ".jpg", ".jpeg"}
CHUNK_SIZE = 1024 * 1024

SIGNATURES = {
    ".pdf": lambda data: data.startswith(b"%PDF-"),
    ".png": lambda data: data.startswith(b"\x89PNG\r\n\x1a\n"),
    ".jpg": lambda data: data.startswith(b"\xff\xd8\xff"),
    ".jpeg": lambda data: data.startswith(b"\xff\xd8\xff"),
}


def validate_file(path: Path, extension: str):
    with path.open("rb") as source:
        header = source.read(16)

    if extension in SIGNATURES:
        if not SIGNATURES[extension](header):
            raise ValueError(
                "File content does not match its declared extension."
            )
        return

    if extension == ".docx":
        if not zipfile.is_zipfile(path):
            raise ValueError("Invalid DOCX archive.")

        try:
            with zipfile.ZipFile(path) as archive:
                entries = archive.infolist()

                if len(entries) > 1000:
                    raise ValueError("DOCX archive contains too many files.")

                total_size = sum(item.file_size for item in entries)

                if total_size > 50 * 1024 * 1024:
                    raise ValueError("DOCX expands beyond the safe processing limit.")

                for item in entries:
                    if item.file_size > 0:
                        ratio = item.file_size / max(item.compress_size, 1)
                        if ratio > 100:
                            raise ValueError("DOCX compression ratio is unsafe.")

                names = set(archive.namelist())

                if (
                    "[Content_Types].xml" not in names
                    or "word/document.xml" not in names
                ):
                    raise ValueError("DOCX document structure is invalid.")

        except zipfile.BadZipFile as error:
            raise ValueError("Invalid DOCX archive.") from error


def document_response(document):
    return {
        "document_id": document.id,
        "claim_id": document.claim_id,
        "original_filename": document.original_filename,
        "file_size": document.file_size,
        "mime_type": document.mime_type,
        "sha256": document.sha256,
        "processing_status": document.processing_status,
        "classification_category": document.classification_category,
        "created_at": (
            document.created_at.isoformat()
            if document.created_at else None
        ),
        "document": document.extraction_result,
        "human_verification_required": True,
    }


@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    claim_id: int | None = Form(default=None),
    db: Session = Depends(get_db),
):
    original_filename = Path(
        (file.filename or "").replace("\\", "/")
    ).name[:255]

    if not original_filename:
        raise HTTPException(400, "A valid filename is required.")

    extension = Path(original_filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            400,
            "Only PDF, DOCX, PNG and JPG files are supported.",
        )

    claim = None

    if claim_id is not None:
        claim = db.query(Claim).filter(Claim.id == claim_id).first()

        if claim is None:
            raise HTTPException(404, "Associated claim not found.")

    max_size = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024

    if max_size <= 0:
        raise HTTPException(500, "Document upload limit is misconfigured.")

    upload_dir = Path(settings.UPLOAD_DIR)
    upload_dir.mkdir(parents=True, exist_ok=True)

    document_id = uuid.uuid4().hex
    stored_filename = f"{document_id}{extension}"
    destination = upload_dir / stored_filename

    size = 0
    digest = hashlib.sha256()
    record_persisted = False

    try:
        with destination.open("wb") as output:
            while True:
                chunk = await file.read(CHUNK_SIZE)

                if not chunk:
                    break

                size += len(chunk)

                if size > max_size:
                    raise HTTPException(
                        413,
                        "Document exceeds the maximum upload size.",
                    )

                digest.update(chunk)
                output.write(chunk)

        if size == 0:
            raise HTTPException(400, "The uploaded document is empty.")

        validate_file(destination, extension)

        extracted = extract_document_text(str(destination))
        extracted_text = (extracted.get("text") or "").strip()

        classification = None
        classification_error = None

        if extracted_text:
            insurance_information = extract_insurance_information(
                extracted_text
            )

            try:
                classification = classify_document_text(extracted_text)
            except Exception as error:
                classification_error = type(error).__name__
                extracted.setdefault("warnings", []).append(
                    "Automatic classification unavailable. "
                    "Manual category selection is required."
                )

            if extracted.get("ocr_unavailable"):
                processing_status = "needs_review"
                processing_message = (
                    "Some document content may be missing because OCR "
                    "was unavailable. Human verification is required."
                )
            else:
                processing_status = "completed"
                processing_message = "Document extraction completed."
        else:
            insurance_information = None
            processing_status = "needs_review"
            processing_message = (
                "No readable text was detected. Manual review is required."
            )

        extracted["insurance_information"] = insurance_information
        extracted["classification"] = classification
        extracted["classification_error"] = classification_error
        extracted["processing_status"] = processing_status
        extracted["processing_message"] = processing_message

        category = (
            classification.get("category")
            if isinstance(classification, dict)
            else None
        )

        mime_types = {
            ".pdf": "application/pdf",
            ".docx": (
                "application/vnd.openxmlformats-officedocument."
                "wordprocessingml.document"
            ),
            ".png": "image/png",
            ".jpg": "image/jpeg",
            ".jpeg": "image/jpeg",
        }

        record = Document(
            id=document_id,
            claim_id=claim.id if claim else None,
            original_filename=original_filename,
            stored_filename=stored_filename,
            stored_path=str(destination.resolve()),
            mime_type=mime_types[extension],
            file_extension=extension,
            file_size=size,
            sha256=digest.hexdigest(),
            processing_status=processing_status,
            classification_category=category,
            extraction_result=extracted,
        )

        db.add(record)
        db.commit()
        record_persisted = True
        db.refresh(record)

        # Preserve the existing upload response fields.
        return {
            "success": True,
            "document_id": document_id,
            "original_filename": original_filename,
            "file_size": size,
            "document": extracted,
            "warnings": extracted.get("warnings", []),
            "human_verification_required": True,
            "claim_id": record.claim_id,
            "sha256": record.sha256,
            "processing_status": record.processing_status,
        }

    except HTTPException:
        db.rollback()
        if not record_persisted:
            destination.unlink(missing_ok=True)
        raise

    except (ValueError, FileNotFoundError) as error:
        db.rollback()
        if not record_persisted:
            destination.unlink(missing_ok=True)
        raise HTTPException(422, str(error)) from error

    except RuntimeError as error:
        db.rollback()
        if not record_persisted:
            destination.unlink(missing_ok=True)
        raise HTTPException(
            503,
            "Document processing service is unavailable.",
        ) from error

    except Exception as error:
        db.rollback()
        if not record_persisted:
            destination.unlink(missing_ok=True)
        print(f"Document processing failed: {type(error).__name__}")
        raise HTTPException(
            500,
            "Document processing failed. Check backend logs.",
        ) from error

    finally:
        await file.close()


@router.get("/{document_id}")
def get_document(
    document_id: str,
    db: Session = Depends(get_db),
):
    document = (
        db.query(Document)
        .filter(Document.id == document_id)
        .first()
    )

    if document is None:
        raise HTTPException(404, "Document not found.")

    return document_response(document)


@router.get("/claim/{claim_id}")
def list_claim_documents(
    claim_id: int,
    db: Session = Depends(get_db),
):
    claim = db.query(Claim).filter(Claim.id == claim_id).first()

    if claim is None:
        raise HTTPException(404, "Claim not found.")

    documents = (
        db.query(Document)
        .filter(Document.claim_id == claim_id)
        .order_by(Document.created_at.desc())
        .all()
    )

    return {
        "claim_id": claim_id,
        "total_documents": len(documents),
        "documents": [
            document_response(item)
            for item in documents
        ],
    }
