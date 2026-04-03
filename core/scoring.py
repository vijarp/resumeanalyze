"""Multi-component resume scoring with explainable breakdown."""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

import numpy as np

from core.features import FeatureExtractor
from core.models import EmbeddingModel


class ResumeScorer:
    def __init__(
        self,
        embedding_model: EmbeddingModel,
        feature_extractor: FeatureExtractor,
    ) -> None:
        self.embed = embedding_model
        self.fx = feature_extractor
        self._weights: Dict[str, float] = {
            "jd_relevance": 35,
            "skill_match": 25,
            "experience_fit": 15,
            "english_quality": 10,
            "impact_score": 10,
            "design_score": 5,
        }

    def set_weights(self, weights: Dict[str, float]) -> None:
        for k, v in weights.items():
            if k in self._weights:
                self._weights[k] = float(v)

    def _norm_weights(self) -> Dict[str, float]:
        total = sum(self._weights.values()) or 1.0
        return {k: v / total for k, v in self._weights.items()}

    def score_resume(
        self,
        resume: Dict[str, Any],
        jd_text: str,
        role_title: str,
        must_have_skills: Optional[List[str]] = None,
        experience_range: Optional[Tuple[float, float]] = None,
    ) -> Dict[str, Any]:
        text = resume.get("text") or ""
        w = self._norm_weights()

        # JD relevance: cosine similarity of embeddings
        if text.strip() and jd_text.strip():
            r = self.embed.encode(text[:12000])
            jd = self.embed.encode(
                f"{role_title}\n{jd_text}"[:12000],
            )
            cos = float(
                np.dot(r[0], jd[0])
                / (np.linalg.norm(r[0]) * np.linalg.norm(jd[0]) + 1e-9)
            )
            jd_score = max(0.0, min(100.0, (cos + 1) * 50))
        else:
            jd_score = 0.0
            cos = 0.0

        skill_sim, must_matched = self.fx.skill_embedding_match(
            text, jd_text, must_have_skills,
        )
        skill_score = skill_sim * 100
        if must_have_skills:
            must_ratio = len(must_matched) / max(1, len(must_have_skills))
            skill_score = 0.7 * skill_score + 0.3 * (must_ratio * 100)

        years = self.fx.experience_years(text)
        if experience_range:
            lo, hi = experience_range
            mid = (lo + hi) / 2
            span = max(hi - lo, 1.0)
            exp_fit = max(0.0, 100.0 - abs(years - mid) / span * 100)
        else:
            exp_fit = min(100.0, 40.0 + years * 8.0)

        wq = self.fx.writing_quality(text)
        english_score = 100.0 * (0.7 * wq["readability"] + 0.3 * wq["length_ok"])

        imp = self.fx.impact_signals(text)
        impact_score = min(100.0, imp["score"] * 100)

        des = self.fx.design_signals(text)
        design_score = min(100.0, des["structure"] * 100)

        components = {
            "jd_relevance": jd_score,
            "skill_match": skill_score,
            "experience_fit": exp_fit,
            "english_quality": english_score,
            "impact_score": impact_score,
            "design_score": design_score,
        }

        overall = sum(components[k] * w[k] for k in components) * (100.0 / 100.0)
        overall = float(max(0.0, min(100.0, overall)))

        explanation = {
            "jd_similarity": round(cos, 4),
            "years_estimated": round(years, 1),
            "must_have_matched": must_matched,
            "impact": imp,
            "writing": wq,
            "design": des,
        }

        return {
            "overall_score": overall,
            "components": components,
            "weights_used": dict(self._weights),
            "normalized_weights": w,
            "explanation": explanation,
        }
