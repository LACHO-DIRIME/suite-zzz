"""
IMV/core/aliases.py
10197210DRM — Capa de Enmascaramiento Preventivo de Salida (Estrategia A)

Propósito:
  Traduce nombres internos del proyecto a sus aliases de protección
  de derechos SOLO en el momento del output (logs, APIs, interfaces).
  El código fuente interno NO se modifica. Tests y CI no se ven afectados.

Referencia: NAMES_ALERT.md — CLUSTER-FERIA_TUE24-03
Fecha de implementación: 2026-03-24
"""

from __future__ import annotations
import re
from functools import wraps
from typing import Any, Callable


# ── Tabla canónica de aliases ────────────────────────────────────
#    Formato: nombre_interno → alias_público
#    Orden importa: los más largos primero para evitar sustituciones parciales.

ALIAS_MAP: dict[str, str] = {
    # Componentes principales
    "10197216LPSR":      "10197216LPSR",
    "10197216CKKDG":    "10197216CKKDG",
    "10197216LSTDNNR":   "10197216LSTDNNR",
    "10197216BLVR":       "10197216BLVR",
    "CHALTÉN":       "10197216CHLTN",
    "CHALTЕН":       "10197216CHLTN",   # variante sin tilde por encoding
    "10197216TNDL":        "10197216TNDL",
    "10197216BRRS":       "10197216BRRS",
    "10197216CRL":        "10197216CRL",
    "10197210DRM":        "10197210DRM",
    "10197216KLL":         "10197216KLL",
    "10197216NR":          "10197216NR",
    "10197216LCH":         "10197216LCH",

    # Dominios y URLs
    "25051810.ar":  "25051810.ar",

    # Alias de usuario / nick operativo
    "09071816.ar": "09071816.ar",

    # Componentes futuros
    "NOVEDADES DE COMPONENTES FUTUROS A INTEGRAR": "23306750PAR",
}

# Compilar regex una sola vez — case-sensitive, word boundaries donde aplica
_PATTERN = re.compile(
    "|".join(re.escape(k) for k in sorted(ALIAS_MAP, key=len, reverse=True))
)


def apply_aliases(text: str) -> str:
    """
    Reemplaza todas las ocurrencias de nombres internos por sus aliases.

    Args:
        text: Cadena de texto que va a ser expuesta al exterior.

    Returns:
        Cadena con nombres internos sustituidos por aliases públicos.

    Example:
        >>> apply_aliases("Sistema 10197216LCH activo, 10197210DRM respondiendo.")
        'Sistema 10197216LCH activo, 10197210DRM respondiendo.'
    """
    return _PATTERN.sub(lambda m: ALIAS_MAP[m.group(0)], text)


def with_alias(func: Callable[..., str]) -> Callable[..., str]:
    """
    Decorador para formatters de output.
    Aplica el enmascaramiento de aliases al valor de retorno (str).

    Usage:
        @with_alias
        def format_log_entry(entry: dict) -> str:
            return f"[{entry['system']}] {entry['message']}"

    El decorador solo actúa si el retorno es str.
    Para retornos dict/list usar apply_aliases() directamente.
    """
    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        result = func(*args, **kwargs)
        if isinstance(result, str):
            return apply_aliases(result)
        return result
    return wrapper


def mask_dict(data: dict) -> dict:
    """
    Aplica aliases recursivamente a los valores string de un diccionario.
    Útil para payloads de API o respuestas JSON antes de serializar.

    Args:
        data: Diccionario con posibles nombres internos en sus valores.

    Returns:
        Nuevo diccionario con valores enmascarados.
    """
    masked: dict = {}
    for k, v in data.items():
        if isinstance(v, str):
            masked[k] = apply_aliases(v)
        elif isinstance(v, dict):
            masked[k] = mask_dict(v)
        elif isinstance(v, list):
            masked[k] = [
                apply_aliases(i) if isinstance(i, str) else mask_dict(i) if isinstance(i, dict) else i for i in v
            ]
        else:
            masked[k] = v
    return masked


# ── Bloque de smoke-test (ejecutar directamente para verificar) ──
if __name__ == "__main__":
    casos = [
        ("10197216LCH",                          "10197216LCH"),
        ("10197210DRM",                         "10197210DRM"),
        ("10197216LPSR",                       "10197216LPSR"),
        ("10197216KLL",                          "10197216KLL"),
        ("10197216NR",                           "10197216NR"),
        ("10197216BLVR",                        "10197216BLVR"),
        ("10197216TNDL",                         "10197216TNDL"),
        ("10197216CRL",                         "10197216CRL"),
        ("CHALTÉN",                        "10197216CHLTN"),
        ("10197216BRRS",                        "10197216BRRS"),
        ("10197216CKKDG",                     "10197216CKKDG"),
        ("25051810.ar",                   "25051810.ar"),
        ("Sistema 10197216LCH activo, 10197210DRM respondiendo.",
         "Sistema 10197216LCH activo, 10197210DRM respondiendo."),
    ]

    ok = 0
    fail = 0
    for entrada, esperado in casos:
        resultado = apply_aliases(entrada)
        estado = "✅" if resultado == esperado else "❌"
        if resultado != esperado:
            fail += 1
            print(f"{estado} '{entrada}' → '{resultado}' (esperado: '{esperado}')")
        else:
            ok += 1
            print(f"{estado} '{entrada}' → '{resultado}'")

    print(f"\n{ok} OK / {fail} FAIL")
