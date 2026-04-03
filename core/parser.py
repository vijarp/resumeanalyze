"""PDF/DOCX parsing and structured resume extraction."""
from __future__ import annotations

import io
import zipfile
from typing import Any, Dict, List, Optional

import pdfplumber
from docx import Document

from core.utils import (
    clean_text,
    extract_email,
    extract_location_hint,
    extract_phone,
    guess_name_from_first_lines,
    section_chunks,
)


class ResumeParser:
    """Parse resume files into a normalized dict."""

    def parse_file(self, content: Optional[bytes], filename: str) -> Dict[str, Any]:
        if not content:
            return {
                "filename": filename,
                "text": "",
                "name": "Unknown",
                "email": None,
                "phone": None,
                "location": None,
                "sections": {},
                "error": "Empty file content",
            }
        fn = (filename or "").lower()
        try:
            if fn.endswith(".pdf"):
                text = self._read_pdf(content)
            elif fn.endswith(".docx"):
                text = self._read_docx(content)
            else:
                return {
                    "filename": filename,
                    "text": "",
                    "name": "Unknown",
                    "error": f"Unsupported extension: {filename}",
                }
        except Exception as e:
            return {
                "filename": filename,
                "text": "",
                "name": "Unknown",
                "error": str(e),
            }

        text = clean_text(text)
        email = extract_email(text)
        phone = extract_phone(text)
        name = guess_name_from_first_lines(text)
        location = extract_location_hint(text)
        sections = section_chunks(text)

        return {
            "filename": filename,
            "text": text,
            "name": name,
            "email": email,
            "phone": phone,
            "location": location,
            "sections": sections,
            "error": None,
        }

    def parse_zip(self, content: bytes) -> List[Dict[str, Any]]:
        out: List[Dict[str, Any]] = []
        with zipfile.ZipFile(io.BytesIO(content)) as zf:
            for info in zf.infolist():
                if info.is_dir():
                    continue
                name = info.filename.split("/")[-1]
                if not name.lower().endswith((".pdf", ".docx")):
                    continue
                try:
                    raw = zf.read(info.filename)
                    out.append(self.parse_file(raw, name))
                except Exception as e:
                    out.append(
                        {
                            "filename": name,
                            "text": "",
                            "name": "Unknown",
                            "error": str(e),
                        }
                    )
        return out

    def _read_pdf(self, content: bytes) -> str:
        parts: List[str] = []
        with pdfplumber.open(io.BytesIO(content)) as pdf:
            for page in pdf.pages:
                t = page.extract_text() or ""
                if t:
                    parts.append(t)
        return "\n".join(parts)

    def _read_docx(self, content: bytes) -> str:
        doc = Document(io.BytesIO(content))
        return "\n".join(p.text for p in doc.paragraphs if p.text)
