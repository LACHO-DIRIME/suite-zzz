"""
TOOLS/axes/axes_runner.py
Runner que ejecuta los 11 ejes sobre contenido dado · lazy imports RAM-seguro
"""
from TOOLS.axes.axis_base import AxisResult
from typing import Dict, List
import importlib

AXIS_CLASSES = {
    "trust": ("TOOLS.axes.axis_trust", "TrustAxis"),
    "gate": ("TOOLS.axes.axis_gate", "GateAxis"),
    "samu": ("TOOLS.axes.axis_samu", "SamuAxis"),
    "crypto": ("TOOLS.axes.axis_crypto", "CryptoAxis"),
    "stacking": ("TOOLS.axes.axis_stacking", "StackingAxis"),
    "social": ("TOOLS.axes.axis_social", "SocialAxis"),
    "method": ("TOOLS.axes.axis_method", "MethodAxis"),
    "activity": ("TOOLS.axes.axis_activity", "ActivityAxis"),
    "work": ("TOOLS.axes.axis_work", "WorkAxis"),
    "keywords": ("TOOLS.axes.axis_keywords", "KeywordsAxis"),
    "cjk": ("TOOLS.axes.axis_cjk", "CJKAxis"),
}

class AxesRunner:
    """Ejecuta ejes de a uno para minimizar RAM."""

    def run(self, content: str) -> Dict:
        import importlib
        results = {}
        total_score = 0.0
        axes_passed = 0

        for name, (module_path, class_name) in AXIS_CLASSES.items():
            # Importar, usar, dejar ir (GC limpia)
            mod = importlib.import_module(module_path)
            cls = getattr(mod, class_name)
            axis = cls()
            result = axis.analyze(content)
            results[name] = result.to_dict()
            total_score += result.score
            if result.valid:
                axes_passed += 1
            # Liberar referencias
            del axis, cls, mod

        n = len(AXIS_CLASSES)
        return {
            "axes": results,
            "aggregate_score": round(total_score / n, 3),
            "axes_passed": axes_passed,
            "axes_count": n,
        }
