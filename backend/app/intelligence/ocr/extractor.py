
import os
import shutil
from pathlib import Path

import fitz
import pytesseract
from docx import Document
from PIL import Image


SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".png", ".jpg", ".jpeg"}

# Windows installation path, with PATH lookup as a fallback.
TESSERACT_CANDIDATES = [
    os.getenv("TESSERACT_CMD"),
    r"C:\Program Files\Tesseract-OCR\tesseract.exe",
    r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
    shutil.which("tesseract"),
]

for candidate in TESSERACT_CANDIDATES:
    if candidate and Path(candidate).is_file():
        pytesseract.pytesseract.tesseract_cmd = str(candidate)
        break


def _run_ocr(image: Image.Image) -> str:
    """Recognize English text in an image using Tesseract."""
    executable = Path(pytesseract.pytesseract.tesseract_cmd)

    if not executable.is_file():
        raise RuntimeError(
            "Tesseract OCR is not configured. Install Tesseract or set "
            "the TESSERACT_CMD environment variable."
        )

    try:
        return pytesseract.image_to_string(
            image,
            lang="eng",
            config="--psm 3",
            timeout=45,
        ).strip()
    except RuntimeError as error:
        raise RuntimeError(
            "OCR timed out or could not process this image. "
            "Try a smaller or clearer document."
        ) from error
    except pytesseract.TesseractNotFoundError as error:
        raise RuntimeError(
            "Tesseract executable could not be launched. "
            "Check the Tesseract installation path."
        ) from error


def _extract_pdf(path: Path) -> dict:
    """Extract native PDF text and OCR scanned pages individually."""
    pages = []
    warnings = []
    ocr_page_count = 0

    try:
        with fitz.open(path) as pdf:
            page_count = len(pdf)

            if page_count == 0:
                raise ValueError("The PDF contains no pages.")

            if page_count > 100:
                raise ValueError(
                    "PDF exceeds the current 100-page processing limit."
                )

            for index, page in enumerate(pdf):
                native_text = page.get_text("text").strip()

                if len(native_text) >= 30:
                    page_text = native_text
                    method = "digital_pdf"
                else:
                    # Render at approximately 144 DPI for OCR.
                    pixmap = page.get_pixmap(
                        matrix=fitz.Matrix(2, 2),
                        alpha=False,
                    )
                    image = Image.frombytes(
                        "RGB",
                        [pixmap.width, pixmap.height],
                        pixmap.samples,
                    )

                    page_text = _run_ocr(image)
                    method = "tesseract_ocr"
                    ocr_page_count += 1

                    if not page_text:
                        warnings.append(
                            f"Page {index + 1}: OCR did not detect readable text."
                        )

                pages.append({
                    "page_number": index + 1,
                    "text": page_text,
                    "extraction_method": method,
                })

    except (fitz.FileDataError, fitz.FileNotFoundError) as error:
        raise ValueError(
            "The PDF could not be opened. It may be damaged or invalid."
        ) from error

    combined_text = "\n\n".join(
        page["text"] for page in pages if page["text"]
    )

    if ocr_page_count == 0:
        overall_method = "digital_pdf"
    elif ocr_page_count == len(pages):
        overall_method = "scanned_pdf_ocr"
    else:
        overall_method = "mixed_pdf"

    if not combined_text:
        warnings.append("No readable text was extracted from this PDF.")

    return {
        "text": combined_text,
        "pages": pages,
        "page_count": len(pages),
        "extraction_method": overall_method,
        "ocr_page_count": ocr_page_count,
        "warnings": warnings,
    }


def _extract_docx(path: Path) -> dict:
    """Extract paragraphs and table contents from a Word document."""
    document = Document(path)
    content = []

    for paragraph in document.paragraphs:
        if paragraph.text.strip():
            content.append(paragraph.text.strip())

    for table in document.tables:
        for row in table.rows:
            cells = [
                cell.text.strip()
                for cell in row.cells
                if cell.text.strip()
            ]
            if cells:
                content.append(" | ".join(cells))

    text = "\n".join(content).strip()

    return {
        "text": text,
        "pages": [{
            "page_number": 1,
            "text": text,
            "extraction_method": "docx",
        }],
        "page_count": 1,
        "extraction_method": "docx",
        "ocr_page_count": 0,
        "warnings": [] if text else [
            "No readable text was found in this Word document."
        ],
    }


def _extract_image(path: Path) -> dict:
    """Extract text from a supported image using Tesseract."""
    try:
        with Image.open(path) as source:
            image = source.convert("RGB")

            if image.width * image.height > 40_000_000:
                raise ValueError(
                    "Image exceeds the 40-megapixel processing limit."
                )

            text = _run_ocr(image)

    except (OSError, Image.DecompressionBombError) as error:
        raise ValueError(
            "The image could not be opened or is too large."
        ) from error

    return {
        "text": text,
        "pages": [{
            "page_number": 1,
            "text": text,
            "extraction_method": "tesseract_ocr",
        }],
        "page_count": 1,
        "extraction_method": "tesseract_ocr",
        "ocr_page_count": 1,
        "warnings": [] if text else [
            "OCR did not detect readable text in this image."
        ],
    }


def extract_document_text(file_path: str) -> dict:
    """
    Extract text from PDF, DOCX and image documents.

    Scanned PDF pages are automatically rendered and passed through OCR.
    Returns page-level text, extraction methods and processing warnings.
    """
    path = Path(file_path)

    if not path.exists() or not path.is_file():
        raise FileNotFoundError("Document not found.")

    extension = path.suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:
        raise ValueError(
            f"Unsupported document format: {extension or 'unknown'}."
        )

    if extension == ".pdf":
        result = _extract_pdf(path)
    elif extension == ".docx":
        result = _extract_docx(path)
    else:
        result = _extract_image(path)

    result.update({
        "filename": path.name,
        "character_count": len(result["text"]),
        "requires_ocr": False,
    })

    return result
