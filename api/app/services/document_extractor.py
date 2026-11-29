"""In-memory extraction and validation for small local job-ad documents."""

from __future__ import annotations

from io import BytesIO
from pathlib import Path

from pypdf import PdfReader


class DocumentInputError(ValueError):
    """Safe, user-facing document validation error with an HTTP status code."""

    def __init__(self, detail: str, status_code: int = 422) -> None:
        super().__init__(detail)
        self.detail = detail
        self.status_code = status_code


def extract_job_text(filename: str, content: bytes, *, max_characters: int) -> str:
    """Validate bytes and extract text without creating an application file."""
    suffix = Path(filename).suffix.casefold()
    if suffix not in {".txt", ".pdf"}:
        raise DocumentInputError("Supported upload formats are .txt and .pdf.", 415)
    if not content:
        raise DocumentInputError("The uploaded file is empty.")

    if suffix == ".txt":
        text = _decode_text_file(content)
    else:
        text = _extract_pdf_text(content)

    if not text.strip():
        raise DocumentInputError("The document contains no extractable text.")
    if len(text) > max_characters:
        raise DocumentInputError(
            f"Extracted text exceeds the {max_characters}-character analysis limit.",
            413,
        )
    return text


def _decode_text_file(content: bytes) -> str:
    if b"%PDF-" in content[:1024]:
        raise DocumentInputError("The file content appears to be a PDF, not a .txt file.", 415)
    try:
        text = content.decode("utf-8-sig")
    except UnicodeDecodeError:
        try:
            text = content.decode("cp1252")
        except UnicodeDecodeError as exc:
            raise DocumentInputError(
                "The .txt file is not valid UTF-8 or Windows-1252 text.", 415
            ) from exc

    # Reject binary payloads disguised as text while allowing common whitespace.
    disallowed_controls = sum(
        ord(character) < 32 and character not in "\t\n\r\f" for character in text
    )
    if "\x00" in text or (text and disallowed_controls / len(text) > 0.01):
        raise DocumentInputError("The .txt file contains binary or unsupported content.", 415)
    return text


def _extract_pdf_text(content: bytes) -> str:
    # A PDF header is required in the first 1024 bytes; filename and MIME alone
    # are not trusted as evidence of the actual format.
    if b"%PDF-" not in content[:1024]:
        raise DocumentInputError("The file content is not a valid PDF document.", 415)
    try:
        reader = PdfReader(BytesIO(content), strict=True)
        if reader.is_encrypted:
            raise DocumentInputError("Password-protected or encrypted PDFs are not supported.")
        pages = reader.pages
        if not pages:
            raise DocumentInputError("The PDF contains no pages or extractable text.")
        extracted_pages = [page.extract_text() or "" for page in pages]
    except DocumentInputError:
        raise
    except Exception as exc:
        # Do not include parser details or document content in errors/logs.
        raise DocumentInputError("The PDF is malformed, corrupted, or could not be read.") from exc
    return "\n".join(extracted_pages)
