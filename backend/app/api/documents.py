import hashlib
import tempfile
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
    Query,
)

from sqlalchemy.orm import Session

from backend.app.core.config import settings
from backend.app.core.security import AuthenticatedUser, get_current_user
from backend.app.database.connection import get_user_db
from backend.app.models.claim import Claim
from backend.app.models.document import Document
from backend.app.services import supabase_storage
from backend.app.services.supabase_storage import SupabaseStorageError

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
                    raise ValueError(
                        "DOCX expands beyond the safe processing limit."
                    )

                for item in entries:
                    if item.file_size > 0:
                        ratio = item.file_size / max(item.compress_size, 1)
                        if ratio > 100:
                            raise ValueError(
                                "DOCX compression ratio is unsafe."
                            )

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
        "classification_status": (
            (document.extraction_result or {}).get("classification_status")
        ),
        "relevance_status": (
            (document.extraction_result or {}).get("relevance_status")
        ),
        "relevance_message": (
            (document.extraction_result or {}).get("relevance_message")
        ),
        "created_at": (
            document.created_at.isoformat()
            if document.created_at else None
        ),
        "document": document.extraction_result,
        "human_verification_required": True,
    }


@router.get("/")
def list_all_documents(
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_user_db),
    current_user: AuthenticatedUser = Depends(get_current_user),
):
    query = db.query(Document).filter(
        Document.owner_id == current_user.id
    )
    total = query.count()
    items = (
        query
        .order_by(Document.created_at.desc(), Document.id.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )
    return {
        "documents": [document_response(item) for item in items],
        "total": total,
        "limit": limit,
        "offset": offset,
        "has_more": offset + len(items) < total,
    }


@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    claim_id: int | None = Form(default=None),
    db: Session = Depends(get_user_db),
    current_user: AuthenticatedUser = Depends(get_current_user),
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
        claim = (
            db.query(Claim)
            .filter(
                Claim.id == claim_id,
                Claim.owner_id == current_user.id,
            )
            .first()
        )

        if claim is None:
            raise HTTPException(404, "Associated claim not found.")

    max_size = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024

    if max_size <= 0:
        raise HTTPException(500, "Document upload limit is misconfigured.")

    if max_size > 15 * 1024 * 1024:
        raise HTTPException(
            500,
            "Application upload limit exceeds the private Storage bucket limit.",
        )

    upload_dir = Path(settings.UPLOAD_DIR)
    upload_dir.mkdir(parents=True, exist_ok=True)

    document_id = uuid.uuid4().hex
    stored_filename = f"{document_id}{extension}"
    destination = None
    object_path = None
    storage_uploaded = False
    record_persisted = False

    size = 0
    digest = hashlib.sha256()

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

    try:
        with tempfile.NamedTemporaryFile(
            mode="wb",
            suffix=extension,
            prefix="claimpilot_",
            dir=upload_dir,
            delete=False,
        ) as output:
            destination = Path(output.name)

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

        classification_status = (
            classification.get("classification_status")
            if isinstance(classification, dict)
            else "classification_unavailable"
        )

        claim_type = (
            str(claim.insurance_type or "").strip().casefold()
            if claim else None
        )

        if claim is None:
            relevance_status = "unassigned"
            relevance_message = "Document is not associated with a claim."
        elif not category:
            relevance_status = (
                "ambiguous"
                if classification_status == "ambiguous"
                else "unclassified"
            )
            relevance_message = (
                "No reliable insurance category was established. "
                "Manual document review is required."
            )
        elif classification_status != "completed":
            relevance_status = "classification_review"
            relevance_message = (
                "Classification requires review before evidence comparison."
            )
        elif str(category).strip().casefold() != claim_type:
            relevance_status = "category_mismatch"
            relevance_message = (
                "The detected insurance category differs from the "
                "associated claim type. This document was not verified "
                "as relevant evidence."
            )
        else:
            relevance_status = "potentially_relevant"
            relevance_message = (
                "The detected category matches the claim type. "
                "Document contents still require human verification."
            )

        extracted["classification_status"] = classification_status
        extracted["relevance_status"] = relevance_status
        extracted["relevance_message"] = relevance_message

        claim_folder = str(claim.id) if claim else "unassigned"
        object_path = (
            f"{current_user.id}/{claim_folder}/{stored_filename}"
        )

        await supabase_storage.upload_object(
            object_path=object_path,
            content=destination.read_bytes(),
            content_type=mime_types[extension],
            access_token=current_user.access_token,
        )
        storage_uploaded = True

        record = Document(
            id=document_id,
            owner_id=current_user.id,
            claim_id=claim.id if claim else None,
            original_filename=original_filename,
            stored_filename=stored_filename,
            stored_path=object_path,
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
            "classification_category": record.classification_category,
            "classification_status": classification_status,
            "relevance_status": relevance_status,
            "relevance_message": relevance_message,
        }

    except HTTPException:
        db.rollback()
        if storage_uploaded and not record_persisted:
            try:
                await supabase_storage.delete_object(
                    object_path,
                    current_user.access_token,
                )
            except SupabaseStorageError:
                pass
        raise

    except (ValueError, FileNotFoundError) as error:
        db.rollback()
        if storage_uploaded and not record_persisted:
            try:
                await supabase_storage.delete_object(
                    object_path,
                    current_user.access_token,
                )
            except SupabaseStorageError:
                pass
        raise HTTPException(422, str(error)) from error

    except (RuntimeError, SupabaseStorageError) as error:
        db.rollback()
        if storage_uploaded and not record_persisted:
            try:
                await supabase_storage.delete_object(
                    object_path,
                    current_user.access_token,
                )
            except SupabaseStorageError:
                pass
        raise HTTPException(
            503,
            "Document storage or processing service is unavailable.",
        ) from error

    except Exception as error:
        db.rollback()
        if storage_uploaded and not record_persisted:
            try:
                await supabase_storage.delete_object(
                    object_path,
                    current_user.access_token,
                )
            except SupabaseStorageError:
                pass
        print(f"Document processing failed: {type(error).__name__}")
        raise HTTPException(
            500,
            "Document processing failed. Check backend logs.",
        ) from error

    finally:
        await file.close()
        if destination is not None:
            destination.unlink(missing_ok=True)


@router.get("/download/{document_id}")
async def get_document_download_url(
    document_id: str,
    db: Session = Depends(get_user_db),
    current_user: AuthenticatedUser = Depends(get_current_user),
):
    document = (
        db.query(Document)
        .filter(
            Document.id == document_id,
            Document.owner_id == current_user.id,
        )
        .first()
    )

    if document is None:
        raise HTTPException(404, "Document not found.")

    try:
        signed_url = await supabase_storage.create_signed_url(
            object_path=document.stored_path,
            access_token=current_user.access_token,
            expires_in=60,
        )
    except SupabaseStorageError as error:
        raise HTTPException(
            503,
            "Unable to create a private document download link.",
        ) from error

    return {
        "document_id": document.id,
        "signed_url": signed_url,
        "expires_in": 60,
    }


@router.get("/claim/{claim_id}")
def list_claim_documents(
    claim_id: int,
    db: Session = Depends(get_user_db),
    current_user: AuthenticatedUser = Depends(get_current_user),
):
    claim = (
        db.query(Claim)
        .filter(
            Claim.id == claim_id,
            Claim.owner_id == current_user.id,
        )
        .first()
    )

    if claim is None:
        raise HTTPException(404, "Claim not found.")

    documents = (
        db.query(Document)
        .filter(
            Document.claim_id == claim_id,
            Document.owner_id == current_user.id,
        )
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


@router.get("/{document_id}")
def get_document(
    document_id: str,
    db: Session = Depends(get_user_db),
    current_user: AuthenticatedUser = Depends(get_current_user),
):
    document = (
        db.query(Document)
        .filter(
            Document.id == document_id,
            Document.owner_id == current_user.id,
        )
        .first()
    )

    if document is None:
        raise HTTPException(404, "Document not found.")

    return document_response(document)
