"""Multi-format contract ingestion (PDF, DOCX, TXT, Image) with OCR Confidence Gate."""

from dataclasses import dataclass
from pathlib import Path
from typing import Callable, List, Optional, Tuple

import docx
import pymupdf

from src.config import settings


@dataclass
class IngestionResult:
    source_path: str
    file_type: str
    text: str
    confidence: float
    abstained: bool
    abstention_reason: Optional[str] = None


def evaluate_ocr_gate(
    ocr_segments: List[Tuple[str, float]],
    threshold: float = settings.ocr_confidence_threshold,
) -> Tuple[str, float, bool, Optional[str]]:
    """Gate 1 (OCR Confidence Gate): reject blurry/noisy captures below threshold."""
    valid_segments = [(txt.strip(), float(conf)) for txt, conf in ocr_segments if txt and txt.strip()]
    if not valid_segments:
        return (
            "",
            0.0,
            True,
            "Ảnh chụp không nhận diện được chữ. Vui lòng chụp lại rõ nét, đủ ánh sáng.",
        )

    avg_conf = sum(conf for _, conf in valid_segments) / len(valid_segments)
    joined_text = "\n".join(txt for txt, _ in valid_segments)

    if avg_conf < threshold:
        return (
            joined_text,
            avg_conf,
            True,
            (
                f"OCR Confidence Gate kích hoạt (độ tin cậy {avg_conf:.2f} < ngưỡng {threshold:.2f}). "
                "Ảnh quá mờ hoặc nhiễu — vui lòng chụp lại rõ hơn để tránh phân tích sai điều khoản."
            ),
        )

    return joined_text, avg_conf, False, None


def _default_easyocr_extract(image_path: Path) -> List[Tuple[str, float]]:
    """Extract (text, confidence) pairs using EasyOCR (lazy-imported)."""
    try:
        import easyocr
    except ImportError as exc:
        raise ImportError(
            "EasyOCR is not installed. Run `pip install easyocr` to process image contracts."
        ) from exc

    reader = easyocr.Reader(["vi", "en"], gpu=False)
    results = reader.readtext(str(image_path))
    return [(text, float(conf)) for _, text, conf in results]


def load_contract(
    file_path: Path,
    ocr_threshold: float = settings.ocr_confidence_threshold,
    ocr_extractor: Optional[Callable[[Path], List[Tuple[str, float]]]] = None,
) -> IngestionResult:
    """Load contract text from TXT, PDF, DOCX, or Image with OCR Confidence Gate."""
    path = Path(file_path)
    suffix = path.suffix.lower()

    if suffix == ".txt":
        text = path.read_text(encoding="utf-8").strip()
        return IngestionResult(str(path), "txt", text, confidence=1.0, abstained=not bool(text))

    if suffix == ".pdf":
        with pymupdf.open(str(path)) as doc:
            pages = [page.get_text("text") for page in doc]
        text = "\n".join(p.strip() for p in pages if p.strip()).strip()
        if not text:
            return IngestionResult(
                str(path),
                "pdf",
                "",
                confidence=0.0,
                abstained=True,
                abstention_reason="PDF dạng ảnh scan không có lớp text. Vui lòng xuất ảnh hoặc chạy OCR.",
            )
        return IngestionResult(str(path), "pdf", text, confidence=1.0, abstained=False)

    if suffix == ".docx":
        document = docx.Document(str(path))
        paragraphs = [p.text.strip() for p in document.paragraphs if p.text.strip()]
        text = "\n".join(paragraphs)
        return IngestionResult(str(path), "docx", text, confidence=1.0, abstained=not bool(text))

    if suffix in {".png", ".jpg", ".jpeg", ".webp"}:
        extractor = ocr_extractor or _default_easyocr_extract
        segments = extractor(path)
        text, avg_conf, abstained, reason = evaluate_ocr_gate(segments, threshold=ocr_threshold)
        return IngestionResult(
            source_path=str(path),
            file_type="image",
            text=text,
            confidence=avg_conf,
            abstained=abstained,
            abstention_reason=reason,
        )

    raise ValueError(f"Unsupported contract format: {suffix}")
