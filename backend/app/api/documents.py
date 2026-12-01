
import uuid
from pathlib import Path

from fastapi import APIRouter, UploadFile, File, HTTPException

from backend.app.core.config import settings
from backend.app.intelligence.ocr.extractor import extract_document_text
from backend.app.intelligence.extraction.insurance_extractor import (
    extract_insurance_information
)


router = APIRouter(
    prefix="/api/documents",
    tags=["Document Intelligence"]
)

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".png", ".jpg", ".jpeg"}
CHUNK_SIZE = 1024 * 1024


@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    original_filename = Path(file.filename or "").name

    if not original_filename:
        raise HTTPException(
            status_code=400,
            detail="A valid filename is required."
        )

    extension = Path(original_filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only PDF, DOCX, PNG and JPG files are supported."
        )

    max_size = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024

    upload_dir = Path(settings.UPLOAD_DIR)
    upload_dir.mkdir(parents=True, exist_ok=True)

    document_id = uuid.uuid4().hex
    destination = upload_dir / f"{document_id}{extension}"

    size = 0

    try:
        with destination.open("wb") as output:
            while True:
                chunk = await file.read(CHUNK_SIZE)

                if not chunk:
                    break

                size += len(chunk)

                if size > max_size:
                    raise HTTPException(
                        status_code=413,
                        detail="Document exceeds the maximum upload size."
                    )

                output.write(chunk)

        if size == 0:
            raise HTTPException(
                status_code=400,
                detail="The uploaded document is empty."
            )

        # Extract text, automatically performing OCR when necessary.
        extracted = extract_document_text(str(destination))

        # Run insurance extraction on the final extracted text.
        if extracted["text"].strip():
            insurance_information = extract_insurance_information(
                extracted["text"]
            )
            processing_status = "completed"
            processing_message = "Document extraction completed."
        else:
            insurance_information = None
            processing_status = "needs_review"
            processing_message = (
                "No readable text was detected. Manual review is required."
            )

        extracted["insurance_information"] = insurance_information
        extracted["processing_status"] = processing_status
        extracted["processing_message"] = processing_message

        return {
            "success": True,
            "document_id": document_id,
            "original_filename": original_filename,
            "file_size": size,
            "document": extracted,
            "warnings": extracted.get("warnings", []),
            "human_verification_required": True,
        }

    except HTTPException:
        destination.unlink(missing_ok=True)
        raise

    except (ValueError, FileNotFoundError) as error:
        destination.unlink(missing_ok=True)

        raise HTTPException(
            status_code=422,
            detail=str(error)
        ) from error

    except RuntimeError as error:
        destination.unlink(missing_ok=True)

        raise HTTPException(
            status_code=503,
            detail=str(error)
        ) from error

    except Exception as error:
        destination.unlink(missing_ok=True)

        # Detailed exception stays in server logs, not in the API response.
        print(f"Document processing error: {type(error).__name__}: {error}")

        raise HTTPException(
            status_code=500,
            detail="Document processing failed. Check backend logs."
        ) from error

    finally:
        await file.close()
