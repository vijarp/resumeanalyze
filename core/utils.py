"""Text cleaning, contact extraction, and resume helpers."""
from __future__ import annotations

import hashlib
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

EMAIL_RE = re.compile(
    r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}",
    re.IGNORECASE,
)
PHONE_RE = re.compile(
    r"(?:\+?\d{1,3}[\s.\-]?)?(?:\(?\d{3}\)?[\s.\-]?)\d{3}[\s.\-]?\d{4}",
    re.IGNORECASE,
)
YEAR_RE = re.compile(r"\b(19|20)\d{2}\b")
MONTH_YEAR = re.compile(
    r"\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*[\s./\-]+\d{4}\b",
    re.IGNORECASE,
)


def clean_text(text: str) -> str:
    if not text:
        return ""
    t = text.replace("\r", "\n")
    t = re.sub(r"[ \t]+", " ", t)
    t = re.sub(r"\n{3,}", "\n\n", t)
    return t.strip()


def extract_email(text: str) -> Optional[str]:
    m = EMAIL_RE.search(text or "")
    return m.group(0) if m else None


def extract_phone(text: str) -> Optional[str]:
    m = PHONE_RE.search(text or "")
    return m.group(0).strip() if m else None


def guess_name_from_first_lines(text: str, max_lines: int = 5) -> str:
    lines = [ln.strip() for ln in (text or "").split("\n") if ln.strip()]
    for line in lines[:max_lines]:
        if EMAIL_RE.search(line) or PHONE_RE.search(line):
            continue
        if 2 <= len(line.split()) <= 5 and not re.search(r"\d{4}", line):
            if re.match(r"^[A-Za-z\s.'\-]+$", line):
                return line.title()
    return "Unknown"


def extract_location_hint(text: str) -> Optional[str]:
    """Lightweight location: line with City, ST or common patterns."""
    for line in (text or "").split("\n")[:40]:
        line = line.strip()
        if re.search(r",\s*[A-Z]{2}\b", line) and len(line) < 80:
            return line
    return None


def section_chunks(text: str) -> Dict[str, str]:
    """Split resume into coarse sections by common headers."""
    headers = {
        "experience": re.compile(
            r"^(experience|employment|work history|professional experience)\s*:?\s*$",
            re.I | re.M,
        ),
        "education": re.compile(r"^(education|academic)\s*:?\s*$", re.I | re.M),
        "skills": re.compile(r"^(skills|technical skills|core competencies)\s*:?\s*$", re.I | re.M),
        "summary": re.compile(r"^(summary|profile|objective)\s*:?\s*$", re.I | re.M),
    }
    out: Dict[str, str] = {}
    lower = text.lower()
    for key, pat in headers.items():
        m = pat.search(text)
        if m:
            start = m.end()
            next_start = len(text)
            for other_pat in headers.values():
                n = other_pat.search(text, start + 1)
                if n and n.start() < next_start:
                    next_start = n.start()
            out[key] = text[start:next_start].strip()
    return out


def years_from_text(text: str) -> Tuple[float, List[int]]:
    """Rough total years from year mentions in experience-like text."""
    years = [int(y.group(0)) for y in YEAR_RE.finditer(text or "")]
    if not years:
        return 0.0, []
    years = sorted(set(years))
    if len(years) < 2:
        return min(1.0, len(years) * 0.5), years
    span = max(years) - min(years)
    return min(float(span), 40.0), years


def cache_key(text: str, prefix: str = "") -> str:
    h = hashlib.sha256((prefix + text).encode("utf-8", errors="ignore")).hexdigest()[:16]
    return h


def ensure_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def safe_json_read(path: Path) -> Any:
    import json

    if not path.exists():
        return {}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)
