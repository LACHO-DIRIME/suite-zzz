"""
LAST_DINNER/last_dinner/theater.py
Integración con LACHO theater. Dry-run: sin Groq, sin IMV completo.
Registra ejecuciones de theater en sesión LAST_DINNER.
"""
import time
from typing import Optional, Dict, List
from last_dinner.core import LastDinner, LDSession

class LDTheaterRunner:
    """
    Dry-run del theater LACHO integrado con LAST_DINNER.
    Ejecuta secuencias canónicas sin LLM, registra en sesión.
    """
    # Secuencias soberanas conocidas para dry-run
    SOVEREIGN_SEQUENCES = [
        "TRUST FOUNDATION =><= .. ok .. x",
        "GATE filter =><= .. ok .. x",
        "SAMU audit =><= .. ok .. x",
        "STACKING cristal =><= .. ok .. x",
        "CRYPTO verify =><= .. ok .. x",
    ]

    def __init__(self, last_dinner: LastDinner):
        self._ld = last_dinner
        self._runs: List[dict] = []

    def run_sequence(self, session_id: str, sequence: str,
                     validate: bool = True) -> dict:
        """
        Ejecuta una secuencia LACHO en dry-run.
        Registra resultado en sesión LAST_DINNER.
        """
        t0 = time.time()
        result = self._dry_run(sequence, validate)
        elapsed = (time.time() - t0) * 1000

        event = self._ld.record_event(session_id, "THEATER_SEQUENCE", {
            "sequence": sequence[:60],
            "valid": result["valid"],
            "score": result["score"],
            "elapsed_ms": round(elapsed, 2),
        })

        run_record = {
            "sequence":  sequence[:60],
            "valid":     result["valid"],
            "score":     result["score"],
            "elapsed_ms": round(elapsed, 2),
            "event_id":  event.event_id if event else None,
        }
        self._runs.append(run_record)
        return run_record

    def run_batch(self, session_id: str,
                  sequences: List[str] = None) -> List[dict]:
        """
        Ejecuta batch de secuencias. Si sequences es None, usa las soberanas.
        Bajo RAM: una a la vez (no concurrente).
        """
        seqs = sequences or self.SOVEREIGN_SEQUENCES
        return [self.run_sequence(session_id, seq) for seq in seqs]

    def _dry_run(self, sequence: str, validate: bool) -> dict:
        """Validación in-process sin LLM ni AxesRunner."""
        seq = sequence.strip()
        has_op   = '=><=' in seq or '=>' in seq
        has_sep  = '..' in seq
        has_ok   = 'ok' in seq.lower()
        has_close = seq.endswith('x') or '.. x' in seq

        # Score simple: proporción de elementos presentes
        elements = [has_op, has_sep, has_ok, has_close]
        score = round(sum(elements) / len(elements), 2)
        valid = score >= 0.75 and has_op and has_sep

        return {"valid": valid, "score": score}

    def get_summary(self) -> dict:
        if not self._runs:
            return {"total": 0, "valid": 0, "avg_score": 0.0}
        valid_count = sum(1 for r in self._runs if r["valid"])
        avg_score   = sum(r["score"] for r in self._runs) / len(self._runs)
        return {
            "total":     len(self._runs),
            "valid":     valid_count,
            "invalid":   len(self._runs) - valid_count,
            "avg_score": round(avg_score, 3),
            "runs":      self._runs,
        }
