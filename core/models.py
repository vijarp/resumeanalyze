"""Embedding model and optional pseudo-labeled quality predictor."""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence, Union

import numpy as np

try:
    from sentence_transformers import SentenceTransformer
except ImportError:  # pragma: no cover
    SentenceTransformer = None  # type: ignore

try:
    from sklearn.linear_model import Ridge
except ImportError:  # pragma: no cover
    Ridge = None  # type: ignore


class EmbeddingModel:
    """Sentence-BERT wrapper with lazy load."""

    def __init__(self, model_name: str = "all-MiniLM-L6-v2") -> None:
        self.model_name = model_name
        self._model = None

    @property
    def model(self):
        if self._model is None:
            if SentenceTransformer is None:
                raise RuntimeError("sentence-transformers is not installed")
            self._model = SentenceTransformer(self.model_name)
        return self._model

    def encode(
        self,
        texts: Union[str, Sequence[str]],
        batch_size: int = 32,
    ) -> np.ndarray:
        if isinstance(texts, str):
            texts = [texts]
        return np.asarray(
            self.model.encode(
                list(texts),
                batch_size=batch_size,
                show_progress_bar=False,
                convert_to_numpy=True,
            )
        )


class QualityPredictor:
    """Lightweight regressor trained on pseudo-labels from scorer outputs."""

    def __init__(self) -> None:
        self._reg = None
        self._fitted = False

    def train_pseudo_labeled(
        self,
        resumes: List[Dict[str, Any]],
        scores: List[Dict[str, Any]],
    ) -> None:
        if len(resumes) < 5 or Ridge is None:
            return
        X: List[List[float]] = []
        y: List[float] = []
        for r, s in zip(resumes, scores):
            t = (r.get("text") or "").lower()
            feat = [
                len(t),
                t.count("\n"),
                len([w for w in t.split() if len(w) > 2]),
                float(s.get("overall_score", 0)),
            ]
            X.append(feat)
            y.append(float(s.get("overall_score", 0)))
        self._reg = Ridge(alpha=1.0)
        self._reg.fit(np.array(X), np.array(y))
        self._fitted = True

    def predict_quality(self, resume: Dict[str, Any]) -> Optional[float]:
        if not self._fitted or self._reg is None:
            return None
        t = (resume.get("text") or "").lower()
        feat = [
            [len(t), t.count("\n"), len([w for w in t.split() if len(w) > 2]), 0.0],
        ]
        return float(self._reg.predict(np.array(feat))[0])
