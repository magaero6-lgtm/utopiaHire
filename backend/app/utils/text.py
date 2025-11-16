from __future__ import annotations

import io
from typing import Tuple

from pdfminer.high_level import extract_text as extract_pdf_text

try:
    import docx  # type: ignore
except ImportError:  # pragma: no cover
    docx = None


def extract_text_from_bytes(filename: str, file_bytes: bytes) -> Tuple[str, str]:
    """Return tuple of (text, content_type)."""
    lowered = filename.lower()
    if lowered.endswith(".pdf"):
        return _extract_pdf(file_bytes), "pdf"
    if lowered.endswith(".docx") and docx is not None:
        return _extract_docx(file_bytes), "docx"
    try:
        return file_bytes.decode("utf-8"), "txt"
    except UnicodeDecodeError:
        return file_bytes.decode("latin-1", errors="ignore"), "txt"


def _extract_pdf(file_bytes: bytes) -> str:
    buffer = io.BytesIO(file_bytes)
    return extract_pdf_text(buffer)


def _extract_docx(file_bytes: bytes) -> str:
    if docx is None:
        return ""
    document = docx.Document(io.BytesIO(file_bytes))
    return "\n".join(paragraph.text for paragraph in document.paragraphs)
