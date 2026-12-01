
import uuid
from pathlib import Path

from fastapi import APIRouter, UploadFile, File, HTTPException

from backend.app.core.config import settings
from backend.app.intelligence.ocr.extractor import extract_document_text
from backend.app.intelligence.extraction.insurance_extractor import (
    extract_insurance_information
)


router = APIRouter(prefix="/api/documents", tags=["Document Intelligence"])

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".png", ".jpg", ".jpeg"}


@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    extension = Path(file.filename or "").suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only PDF, DOCX, PNG and JPG files are supported."
        )

    max_size = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024

    upload_dir = Path(settings.UPLOAD_DIR)
    upload_dir.mkdir(parents=True, exist_ok=True)

    stored_name = f"{uuid.uuid4().hex}{extension}"
    destination = upload_dir / stored_name

    size = 0

    try:
        with destination.open("wb") as output:
            while chunk := await file.read(1024 * 1024):
                size += len(chunk)

                if size > max_size:
                    raise HTTPException(
                        status_code=413,
                        detail="Document exceeds the maximum upload size."
                    )

                output.write(chunk)

        extracted = extract_document_text(str(destination))

        if extracted["requires_ocr"]:
            extracted["insurance_information"] = None
            extracted["processing_message"] = (
                "Scanned PDF detected. OCR processing is required."
            )
        else:
            extracted["insurance_information"] = (
                extract_insurance_information(extracted["text"])
            )
            extracted["processing_message"] = (
                "Document text extraction completed."
            )

        return {
            "success": True,
            "document_id": stored_name.split(".")[0],
            "original_filename": file.filename,
            "file_size": size,
            "document": extracted
        }

    except HTTPException:
        destination.unlink(missing_ok=True)
        raise

    except Exception as error:
        destination.unlink(missing_ok=True)
        raise HTTPException(
            status_code=500,
            detail=f"Document processing failed: {str(error)}"
        ) from error

    finally:
        await file.close()
