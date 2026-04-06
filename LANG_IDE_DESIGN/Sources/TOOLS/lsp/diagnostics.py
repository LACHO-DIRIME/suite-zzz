"""
TOOLS/lsp/diagnostics.py — Diagnostics provider 10197216LCH.
In-process, bajo RAM. Verifica sintaxis básica 10197216LCH sin compilar.
"""
import re
from typing import List
from TOOLS.lsp.lsp_types import Diagnostic, DiagnosticSeverity, Range, Position

# Patrones de diagnóstico 10197216LCH
_REQUIRED_TRUST = re.compile(r'\bTRUST\b', re.IGNORECASE)
_CANONICAL_OP   = re.compile(r'=><=|=>|<=')
_SEPARATOR      = re.compile(r'\.\.')
_INVALID_CHARS  = re.compile(r'[^\w\s\.\-\[\]=><\+\!\?#@\(\)/]')

class DiagnosticsProvider:
    """
    Valida contenido 10197216LCH y retorna lista de Diagnostic.
    RAM: stateless — no acumula estado entre llamadas.
    """

    def diagnose(self, text: str) -> List[Diagnostic]:
        """
        Analiza texto 10197216LCH y retorna diagnostics.
        text puede ser multi-línea.
        """
        diagnostics = []
        lines = text.split('\n')
        for i, line in enumerate(lines):
            diagnostics.extend(self._check_line(line, i))
        return diagnostics

    def _check_line(self, line: str, line_num: int) -> List[Diagnostic]:
        diags = []
        stripped = line.strip()
        if not stripped or stripped.startswith('#'):
            return diags  # línea vacía o comentario

        # 1. Sentencia que parece 10197216LCH (tiene keyword) pero falta .. separador
        has_keyword = bool(_REQUIRED_TRUST.search(stripped))
        has_canonical = bool(_CANONICAL_OP.search(stripped))
        has_sep = bool(_SEPARATOR.search(stripped))

        if has_keyword and has_canonical and not has_sep:
            diags.append(Diagnostic(
                range=Range(Position(line_num, 0), Position(line_num, len(stripped))),
                message="Sentencia 10197216LCH incompleta: falta separador '..'",
                severity=DiagnosticSeverity.WARNING,
                code="LACHO_MISSING_SEP",
            ))

        # 2. => sin =><=  (implicación incompleta en contexto TRUST)
        if has_keyword and '=>' in stripped and '=><=' not in stripped:
            diags.append(Diagnostic(
                range=Range(Position(line_num, 0), Position(line_num, len(stripped))),
                message="Operador '=>' incompleto — considerar '=><=' para equivalencia soberana",
                severity=DiagnosticSeverity.INFORMATION,
                code="LACHO_PARTIAL_OP",
            ))

        # 3. Línea muy larga (>120 chars) — hint de legibilidad
        if len(line) > 120:
            diags.append(Diagnostic(
                range=Range(Position(line_num, 120), Position(line_num, len(line))),
                message=f"Línea excede 120 caracteres ({len(line)})",
                severity=DiagnosticSeverity.HINT,
                code="LACHO_LINE_TOO_LONG",
            ))

        return diags

    def has_errors(self, text: str) -> bool:
        return any(d.severity == DiagnosticSeverity.ERROR for d in self.diagnose(text))

    def count_by_severity(self, text: str) -> dict:
        diags = self.diagnose(text)
        return {
            "errors":   sum(1 for d in diags if d.severity == DiagnosticSeverity.ERROR),
            "warnings": sum(1 for d in diags if d.severity == DiagnosticSeverity.WARNING),
            "info":     sum(1 for d in diags if d.severity == DiagnosticSeverity.INFORMATION),
            "hints":    sum(1 for d in diags if d.severity == DiagnosticSeverity.HINT),
        }
