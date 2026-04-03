"""
Resume Intelligence Dashboard - Core Module
"""

__version__ = "1.0.0"

from core.parser import ResumeParser
from core.models import EmbeddingModel, QualityPredictor
from core.features import FeatureExtractor
from core.scoring import ResumeScorer

__all__ = [
    "ResumeParser",
    "EmbeddingModel",
    "QualityPredictor",
    "FeatureExtractor",
    "ResumeScorer",
]
