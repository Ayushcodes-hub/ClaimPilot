import pymupdf
from PIL import Image

from backend.app.intelligence.ocr import extractor


def test_image_ocr_unavailable_is_reported_for_manual_review(
    tmp_path, monkeypatch
):
    path = tmp_path / "claim.png"
    Image.new("RGB", (400, 200), "white").save(path)

    def unavailable(_image):
        raise RuntimeError("OCR unavailable")

    monkeypatch.setattr(extractor, "_run_ocr", unavailable)
    result = extractor.extract_document_text(str(path))

    assert result["text"] == ""
    assert result["ocr_unavailable"] is True
    assert result["ocr_used"] is False
    assert result["requires_ocr"] is True
    assert result["extraction_method"] == "ocr_unavailable"
    assert result["ocr_page_count"] == 0
    assert result["warnings"]
    assert path.exists()


def test_scanned_pdf_ocr_unavailable_is_reported(
    tmp_path, monkeypatch
):
    path = tmp_path / "scanned.pdf"
    pdf = pymupdf.open()
    pdf.new_page()
    pdf.save(str(path))
    pdf.close()

    def unavailable(_image):
        raise RuntimeError("OCR unavailable")

    monkeypatch.setattr(extractor, "_run_ocr", unavailable)
    result = extractor.extract_document_text(str(path))

    assert result["text"] == ""
    assert result["ocr_unavailable"] is True
    assert result["ocr_used"] is False
    assert result["requires_ocr"] is True
    assert result["extraction_method"] == "ocr_unavailable"
    assert result["ocr_page_count"] == 0
    assert result["warnings"]
    assert path.exists()


def test_digital_pdf_does_not_require_ocr(tmp_path):
    path = tmp_path / "digital.pdf"
    pdf = pymupdf.open()
    page = pdf.new_page()
    page.insert_text(
        (72, 72),
        "Insurance claim document with sufficient native text "
        "to bypass optical character recognition.",
    )
    pdf.save(str(path))
    pdf.close()

    result = extractor.extract_document_text(str(path))

    assert result["extraction_method"] == "digital_pdf"
    assert result["ocr_used"] is False
    assert result["ocr_unavailable"] is False
    assert result["requires_ocr"] is False
    assert result["ocr_page_count"] == 0
    assert "Insurance claim document" in result["text"]
