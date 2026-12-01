
import os
import shutil
from pathlib import Path

import pymupdf
import pytesseract
from docx import Document
from PIL import Image, ImageOps


SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".png", ".jpg", ".jpeg"}

MAX_PDF_PAGES = 100
MAX_IMAGE_PIXELS = 40_000_000
MAX_RENDER_PIXELS = 25_000_000
MIN_NATIVE_TEXT_LENGTH = 30
OCR_TIMEOUT_SECONDS = 45

# Locate Tesseract without depending on the Windows PATH.
TESSERACT_CANDIDATES = [
    os.getenv("TESSERACT_CMD"),
    r"C:\Program Files\Tesseract-OCR\tesseract.exe",
    r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
    shutil.which("tesseract"),
]


def _configure_tesseract() -> str:
    """Find and configure the Tesseract executable when OCR is needed."""
    for candidate in TESSERACT_CANDIDATES:
        if not candidate:
            continue

        executable = Path(candidate).expanduser()

        if executable.is_file():
            pytesseract.pytesseract.tesseract_cmd = str(executable)
            return str(executable)

    raise RuntimeError(
        "Tesseract OCR executable was not found. "
        "Install Tesseract or set TESSERACT_CMD to its full executable path."
    )


def _run_ocr(image: Image.Image) -> str:
    """Run English OCR on an image."""
    _configure_tesseract()

    try:
        return pytesseract.image_to_string(
            image,
            lang="eng",
            config="--oem 3 --psm 3",
            timeout=OCR_TIMEOUT_SECONDS,
        ).strip()

    except pytesseract.TesseractNotFoundError as error:
        raise RuntimeError(
            "Tesseract could not be launched. Check its installation path."
        ) from error

    except pytesseract.TesseractError as error:
        raise RuntimeError(
            "Tesseract could not process the image. "
            "Check that English language data is installed."
        ) from error

    except RuntimeError as error:
        raise RuntimeError(
            "OCR timed out or failed. Try a smaller or clearer document."
        ) from error


def _render_pdf_page(page: pymupdf.Page) -> Image.Image:
    """Render a PDF page while limiting memory usage."""
    rect = page.rect

    if rect.width <= 0 or rect.height <= 0:
        raise ValueError("The PDF contains a page with invalid dimensions.")

    zoom = 2.0
    estimated_pixels = rect.width * rect.height * zoom * zoom

    if estimated_pixels > MAX_RENDER_PIXELS:
        zoom = (MAX_RENDER_PIXELS / (rect.width * rect.height)) ** 0.5

    if zoom < 0.25:
        raise ValueError(
            "A PDF page is unusually large and cannot be safely rendered."
        )

    pixmap = page.get_pixmap(
        matrix=pymupdf.Matrix(zoom, zoom),
        colorspace=pymupdf.csRGB,
        alpha=False,
    )

    if pixmap.width * pixmap.height > MAX_RENDER_PIXELS:
        raise ValueError("Rendered PDF page exceeds the pixel limit.")

    return Image.frombytes(
        "RGB",
        (pixmap.width, pixmap.height),
        pixmap.samples,
    )


def _extract_pdf(path: Path) -> dict:
    """Extract digital PDF text and OCR scanned pages individually."""
    pages = []
    warnings = []
    ocr_page_count = 0
    ocr_unavailable = False

    try:
        pdf = pymupdf.open(str(path))
    except Exception as error:
        raise ValueError(
            "The PDF could not be opened. It may be invalid or damaged."
        ) from error

    with pdf:
        page_count = len(pdf)

        if page_count == 0:
            raise ValueError("The PDF contains no pages.")

        if page_count > MAX_PDF_PAGES:
            raise ValueError(
                f"PDF exceeds the {MAX_PDF_PAGES}-page processing limit."
            )

        for index, page in enumerate(pdf):
            native_text = page.get_text("text").strip()

            if len(native_text) >= MIN_NATIVE_TEXT_LENGTH:
                page_text = native_text
                method = "digital_pdf"

            else:
                image = _render_pdf_page(page)

                try:
                    page_text = _run_ocr(image)
                    ocr_page_count += 1
                    method = "tesseract_ocr"
                except RuntimeError:
                    page_text = native_text
                    method = "ocr_unavailable"
                    ocr_unavailable = True
                    warnings.append(
                        f"Page {index + 1}: OCR service unavailable. "
                        "Manual document review is required."
                    )

                # Do not discard native text if OCR returns nothing.
                if not page_text and native_text:
                    page_text = native_text
                    method = "digital_pdf_fallback"

                if not page_text:
                    warnings.append(
                        f"Page {index + 1}: No readable text was detected."
                    )

            pages.append({
                "page_number": index + 1,
                "text": page_text,
                "extraction_method": method,
            })

    combined_text = "\n\n".join(
        page["text"] for page in pages if page["text"]
    )

    if ocr_unavailable and ocr_page_count == 0:
        overall_method = "ocr_unavailable"
    elif ocr_unavailable:
        overall_method = "mixed_pdf"
    elif ocr_page_count == 0:
        overall_method = "digital_pdf"
    elif ocr_page_count == page_count:
        overall_method = "scanned_pdf_ocr"
    else:
        overall_method = "mixed_pdf"

    if not combined_text:
        warnings.append("No readable text was extracted from this PDF.")

    return {
        "text": combined_text,
        "pages": pages,
        "page_count": page_count,
        "extraction_method": overall_method,
        "ocr_page_count": ocr_page_count,
        "ocr_unavailable": ocr_unavailable,
        "warnings": warnings,
    }


def _extract_docx(path: Path) -> dict:
    """Extract paragraphs and tables from a Word document."""
    try:
        document = Document(str(path))
    except Exception as error:
        raise ValueError(
            "The Word document could not be opened. "
            "It may be invalid or damaged."
        ) from error

    content = []

    for paragraph in document.paragraphs:
        value = paragraph.text.strip()

        if value:
            content.append(value)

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
    """Extract text from an image using Tesseract."""
    ocr_unavailable = False

    try:
        with Image.open(path) as source:
            if source.width * source.height > MAX_IMAGE_PIXELS:
                raise ValueError(
                    "Image exceeds the 40-megapixel processing limit."
                )

            image = ImageOps.exif_transpose(source).convert("RGB")

            try:
                text = _run_ocr(image)
            except RuntimeError:
                text = ""
                ocr_unavailable = True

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
        "extraction_method": (
            "ocr_unavailable" if ocr_unavailable else "tesseract_ocr"
        ),
        "ocr_page_count": 0 if ocr_unavailable else 1,
        "ocr_unavailable": ocr_unavailable,
        "warnings": (
            ["OCR service unavailable. Manual document review is required."]
            if ocr_unavailable
            else (
                [] if text else
                ["OCR did not detect readable text in this image."]
            )
        ),
    }


def extract_document_text(file_path: str) -> dict:
    """
    Extract text from PDF, DOCX, PNG and JPG documents.

    PDF:
        Uses native extraction for digital pages and OCR for scanned pages.

    DOCX:
        Extracts paragraphs and tables.

    Images:
        Uses Tesseract OCR.

    Returns:
        Filename, extracted text, page-level data, processing methods,
        OCR page count, character count and warnings.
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
        "ocr_used": result.get("ocr_page_count", 0) > 0,
        "ocr_unavailable": bool(result.get("ocr_unavailable", False)),
        "requires_ocr": bool(result.get("ocr_unavailable", False)),
    })

    return result
