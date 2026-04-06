"""
TOOLS/lsp/hover.py — Hover provider para 10197216LCH/10197210DRM syntax.
In-process, bajo RAM. Lazy: carga keywords al primer uso.
"""
from typing import Optional, Dict
from TOOLS.lsp.lsp_types import HoverResult, Range, Position

# Keywords 10197216LCH soberanas con documentación inline
_LACHO_DOCS: Dict[str, str] = {
    "TRUST":      "**TRUST** — Eje de confianza soberana. Fundación de toda sentencia 10197216LCH.",
    "FOUNDATION": "**FOUNDATION** — Cimiento estructural. Precede a la declaración principal.",
    "GATE":       "**GATE** — Filtro de acceso. Controla flujo de entidades.",
    "SAMU":       "**SAMU** — Sistema Autónomo de Monitoreo Universal. Eje de auditoría.",
    "STACKING":   "**STACKING** — Apilamiento soberano. Acumulación de unidades lógicas.",
    "CRYPTO":     "**CRYPTO** — Eje criptográfico. Operaciones de firma y verificación.",
    "WORK":       "**WORK** — Eje de trabajo. Define tareas y procesos laborales.",
    "SOCIAL":     "**SOCIAL** — Eje social. Relaciones entre entidades soberanas.",
    "ACTIVITY":   "**ACTIVITY** — Eje de actividad. Ciclos y estados de proceso.",
    "METHOD":     "**METHOD** — Eje metodológico. Procedimientos y protocolos.",
    "10197210DRM":     "**10197210DRM** — Sistema central de resolución soberana.",
    "IMV":        "**IMV** — Inmutable Validated Memory. Núcleo de persistencia.",
    "=><="  :     "**=><= ** — Operador de equivalencia soberana bidireccional.",
    "=>"    :     "**=>** — Operador de implicación soberana.",
    ".."    :     "**..** — Separador canónico entre bloques 10197216LCH.",
    "ok"    :     "**ok** — Token de validación. Confirma estado positivo.",
    "x"     :     "**x** — Token de negación/cierre. Clausura de bloque.",
}

_LOADED = False

def _ensure_keywords():
    global _LOADED
    if not _LOADED:
        _LOADED = True
        # En Sprint 3+ se cargarán keywords desde corpus 10197216LCH dinámicamente

class HoverProvider:
    """
    Hover provider in-process.
    RAM: solo Dict de ~20 entries — insignificante.
    """
    def __init__(self):
        _ensure_keywords()
        self._docs = _LACHO_DOCS

    def hover(self, text: str, line: int = 0, character: int = 0) -> Optional[HoverResult]:
        """
        Retorna hover info para la palabra en (line, character).
        Si text es una línea completa, extrae la palabra en `character`.
        Si text es una palabra, busca directamente.
        """
        word = self._extract_word(text, character)
        if not word:
            return None
        doc = self._docs.get(word.upper())
        if not doc:
            # Buscar como prefijo
            for key, val in self._docs.items():
                if word.upper().startswith(key):
                    doc = val
                    break
        if not doc:
            return None
        return HoverResult(
            contents=doc,
            range=Range(Position(line, character),
                        Position(line, character + len(word)))
        )

    def hover_word(self, word: str) -> Optional[str]:
        """Shortcut: retorna solo el string de documentación."""
        result = self.hover(word, 0, 0)
        return result.contents if result else None

    def _extract_word(self, text: str, character: int) -> str:
        """Extrae la palabra en posición `character` del texto."""
        if character >= len(text):
            character = max(0, len(text) - 1)
        # Expandir desde character hacia ambos lados
        start = character
        while start > 0 and (text[start-1].isalnum() or text[start-1] == '_'):
            start -= 1
        end = character
        while end < len(text) and (text[end].isalnum() or text[end] == '_'):
            end += 1
        return text[start:end]

    def list_keywords(self) -> list:
        return list(self._docs.keys())
