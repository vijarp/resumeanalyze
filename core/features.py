"""Feature extraction: skills, experience, writing, impact, design."""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

import numpy as np

from core.models import EmbeddingModel
from core.utils import years_from_text

try:
    import textstat
except ImportError:  # pragma: no cover
    textstat = None  # type: ignore


class FeatureExtractor:
    def __init__(self, embedding_model: EmbeddingModel, taxonomy_path: Optional[Path] = None) -> None:
        self.embed = embedding_model
        root = Path(__file__).resolve().parent.parent
        path = taxonomy_path or (root / "data" / "skills_taxonomy.json")
        self._taxonomy = self._load_taxonomy(path)
        self._all_skills: List[str] = []
        for _, skills in self._taxonomy.items():
            self._all_skills.extend(skills)
        self._skill_set = {s.lower() for s in self._all_skills}

    @staticmethod
    def _load_taxonomy(path: Path) -> Dict[str, List[str]]:
        if not path.exists():
            return {"general": ["python", "sql", "aws"]}
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        out: Dict[str, List[str]] = {}
        for k, v in data.items():
            if k.startswith("_") or not isinstance(v, list):
                continue
            out[k] = [str(x).lower() for x in v]
        return out

    def extract_skills(self, text: str) -> List[str]:
        t = (text or "").lower()
        found: Set[str] = set()
        for skill in self._all_skills:
            if skill.lower() in t:
                found.add(skill.lower())
        return sorted(found)

    def skill_embedding_match(
        self,
        resume_text: str,
        jd_text: str,
        must_have: Optional[List[str]] = None,
    ) -> Tuple[float, List[str]]:
        """Return match score 0-1 and matched must-haves."""
        if not resume_text.strip() or not jd_text.strip():
            return 0.0, []
        r = self.embed.encode(resume_text[:8000])
        j = self.embed.encode(jd_text[:8000])
        sim = float(
            np.dot(r[0], j[0])
            / (np.linalg.norm(r[0]) * np.linalg.norm(j[0]) + 1e-9)
        )
        sim = max(0.0, min(1.0, (sim + 1) / 2))
        matched: List[str] = []
        if must_have:
            low = resume_text.lower()
            for s in must_have:
                if s.lower() in low:
                    matched.append(s)
        return sim, matched

    def experience_years(self, text: str) -> float:
        exp_section = text
        years, _ = years_from_text(exp_section)
        return float(years)

    def impact_signals(self, text: str) -> Dict[str, Any]:
        t = text or ""
        pct = len(re.findall(r"\d+%", t))
        money = len(re.findall(r"\$[\d,]+|\d+\s*(k|m|million|billion)\b", t, re.I))
        bullets = len(re.findall(r"^[\-\u2022*]\s", t, re.M))
        verbs = len(re.findall(r"\b(led|built|scaled|improved|reduced|increased)\b", t, re.I))
        score = min(1.0, (pct * 0.15 + money * 0.1 + min(bullets, 20) * 0.03 + verbs * 0.05))
        return {"score": score, "percent_metrics": pct, "bullets": bullets}

    def writing_quality(self, text: str) -> Dict[str, Any]:
        if not text.strip():
            return {"readability": 0.0, "length_ok": 0.0}
        words = len(text.split())
        if textstat:
            try:
                fk = textstat.flesch_kincaid_grade(text)
                readability = max(0.0, min(1.0, 1.0 - (fk / 20)))
            except Exception:
                readability = 0.5
        else:
            readability = 0.5
        length_ok = 1.0 if 200 <= words <= 2000 else 0.6
        return {"readability": float(readability), "length_ok": length_ok, "words": words}

    def design_signals(self, text: str) -> Dict[str, Any]:
        t = text or ""
        lines = [ln for ln in t.split("\n") if ln.strip()]
        has_sections = bool(
            re.search(
                r"(experience|education|skills|summary)",
                t,
                re.I,
            )
        )
        structure = 0.4 + (0.3 if has_sections else 0) + min(0.3, len(lines) / 100)
        return {"structure": min(1.0, structure), "lines": len(lines)}
