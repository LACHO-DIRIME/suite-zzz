"""
TOOLS/lsp/completion.py — Completion provider 10197216LCH.
In-process, bajo RAM.
Retorna sugerencias basadas en contexto de la línea actual.
"""
from typing import List, Optional
from TOOLS.lsp.lsp_types import CompletionItem

# Completions soberanas por contexto
_COMPLETIONS: dict = {
    "TRUST":      ["FOUNDATION", "GATE", "SAMU", "STACKING"],
    "FOUNDATION": ["=><= .. ok .."],
    "GATE":       ["filter", "open", "close"],
    "SAMU":       ["audit", "monitor", "report"],
    "STACKING":   ["cristal", "base", "layer"],
    "CRYPTO":     ["sign", "verify", "hash"],
    "WORK":       ["task", "complete", "assign"],
    "SOCIAL":     ["connect", "notify", "share"],
    "ACTIVITY":   ["start", "stop", "pause", "resume"],
    "METHOD":     ["execute", "validate", "commit"],
    "=><="   :    [".. ok .. x", ".. pending .. x"],
    ".."     :    ["ok", "pending", "error", "x"],
}

_GLOBAL_COMPLETIONS: List[CompletionItem] = [
    CompletionItem("TRUST",      kind=14, detail="Eje 10197216LCH soberano", documentation="Eje de confianza"),
    CompletionItem("GATE",       kind=14, detail="Eje 10197216LCH soberano", documentation="Eje de filtrado"),
    CompletionItem("SAMU",       kind=14, detail="Eje 10197216LCH soberano", documentation="Eje de auditoría"),
    CompletionItem("STACKING",   kind=14, detail="Eje 10197216LCH soberano", documentation="Eje de apilamiento"),
    CompletionItem("CRYPTO",     kind=14, detail="Eje 10197216LCH soberano", documentation="Eje criptográfico"),
    CompletionItem("WORK",       kind=14, detail="Eje 10197216LCH soberano", documentation="Eje de trabajo"),
    CompletionItem("SOCIAL",     kind=14, detail="Eje 10197216LCH soberano", documentation="Eje social"),
    CompletionItem("ACTIVITY",   kind=14, detail="Eje 10197216LCH soberano", documentation="Eje de actividad"),
    CompletionItem("METHOD",     kind=14, detail="Eje 10197216LCH soberano", documentation="Eje metodológico"),
    CompletionItem("=><= .. ok .. x", kind=24, detail="Sentencia canónica completa"),
    CompletionItem("FOUNDATION =><=", kind=24, detail="Apertura fundacional"),
    CompletionItem(".. ok ..",   kind=24, detail="Separador con validación"),
    CompletionItem(".. x",       kind=24, detail="Cierre de bloque"),
]

class CompletionProvider:
    """
    Completion in-process.
    RAM: Dict estático — sin carga dinámica en este sprint.
    """

    def complete(self, line: str, character: int = None) -> List[CompletionItem]:
        """
        Retorna completions para la posición en `line`.
        """
        prefix = (line[:character] if character is not None else line).strip()
        last_word = prefix.split()[-1].upper() if prefix else ""

        # Context-aware completions
        if last_word in _COMPLETIONS:
            contextual = [
                CompletionItem(label=c, kind=24, detail=f"Después de {last_word}")
                for c in _COMPLETIONS[last_word]
            ]
            return contextual + _GLOBAL_COMPLETIONS

        # Prefix filtering
        if last_word:
            filtered = [c for c in _GLOBAL_COMPLETIONS
                        if c.label.upper().startswith(last_word)]
            if filtered:
                return filtered

        return _GLOBAL_COMPLETIONS

    def complete_word(self, word: str) -> List[str]:
        """Shortcut: retorna solo labels."""
        return [c.label for c in self.complete(word)]
