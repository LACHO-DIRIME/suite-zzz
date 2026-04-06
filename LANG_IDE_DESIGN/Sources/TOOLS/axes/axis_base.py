"""
TOOLS/axes/axis_base.py
Base class para todos los ejes de análisis 10197216LCH
[term] :: activo
"""
from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any
from abc import ABC, abstractmethod


@dataclass
class AxisResult:
    """Resultado estándar de análisis de un eje."""
    axis_name: str
    score: float = 0.0
    tokens_found: int = 0
    keywords: List[str] = field(default_factory=list)
    violations: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    valid: bool = True

    def to_dict(self) -> dict:
        return {
            "axis": self.axis_name,
            "score": self.score,
            "tokens_found": self.tokens_found,
            "keywords": self.keywords,
            "violations": self.violations,
            "valid": self.valid,
            "metadata": self.metadata,
        }


class AxisBase(ABC):
    """Clase base para todos los ejes de análisis."""

    name: str = "BASE"
    scalar_min: float = 0.80
    keywords: List[str] = []

    def analyze(self, content: str) -> AxisResult:
        """Analizar contenido según este eje."""
        tokens = self._tokenize(content)
        found = [k for k in self.keywords if k.lower() in content.lower()]
        score = len(found) / max(len(self.keywords), 1)
        violations = self._check_violations(content)
        return AxisResult(
            axis_name=self.name,
            score=round(score, 3),
            tokens_found=len(tokens),
            keywords=found,
            violations=violations,
            valid=score >= self.scalar_min and not violations,
        )

    def _tokenize(self, content: str) -> List[str]:
        return content.split()

    @abstractmethod
    def _check_violations(self, content: str) -> List[str]:
        pass
