"""
DIRIME IMV — foundation.py
[foundation] :: condiciones irreducibles de existencia soberana
[scope]      :: perímetro de operación declarado
[term]       :: horizonte temporal activo

Referencia canónica:
  BIBLIO-SOURCES(TRUST_FOUNDATION).txt
  BIBLIO-SOURCES(TRUST_SCOPE).txt
  BIBLIO-SOURCES(TRUST_TERM).txt
"""

from __future__ import annotations
import os
import sys
from functools import lru_cache
import json
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Optional


# ── Estados soberanos ────────────────────────────────────────────
class FoundationStatus(Enum):
    OK = "OK"
    DEGRADED = "DEGRADED"
    COMPROMISED = "COMPROMISED"


class ScopeStatus(Enum):
    ACTIVE = "ACTIVE"
    EXCEEDED = "EXCEEDED"
    UNDEFINED = "UNDEFINED"


class TermStatus(Enum):
    ACTIVE = "ACTIVE"
    EXPIRED = "EXPIRED"
    OPEN = "OPEN"          # term declarado sin fecha límite


# ── Excepciones soberanas ─────────────────────────────────────────
class SovereignError(Exception):
    """Error base soberano — todo error DIRIME hereda de aquí."""
    pass


class FoundationError(SovereignError):
    """[foundation] violado — el suelo soberano está comprometido."""
    pass


class ScopeError(SovereignError):
    """[scope] excedido — la operación está fuera del perímetro soberano."""
    pass


class TermError(SovereignError):
    """[term] vencido — el horizonte temporal soberano expiró."""
    pass


# ── Modelos soberanos ─────────────────────────────────────────────
@dataclass
class Foundation:
    """
    [foundation] — condiciones irreducibles de existencia.
    Si COMPROMISED: todo se detiene. Sin excepción soberana.
    """
    status: FoundationStatus = FoundationStatus.OK
    identity_verified: bool = True
    corpus_accessible: bool = True
    ledger_available: bool = True
    notes: list[str] = field(default_factory=list)

    def is_operative(self) -> bool:
        """True solo si OK. DEGRADED permite operación limitada.
        COMPROMISED detiene todo soberanamente."""
        return self.status != FoundationStatus.COMPROMISED

    def verify(self) -> None:
        """Verificación soberana activa. Lanza FoundationError si compromised."""
        if self.status == FoundationStatus.COMPROMISED:
            raise FoundationError(
                f"[foundation] COMPROMISED — sistema detenido soberanamente. "
                f"Notas: {self.notes}"
            )


@dataclass
class Scope:
    """
    [scope] — perímetro soberano de operación.
    Toda verdad del sistema es local: declara su alcance o no es válida.
    """
    name: str = "IMV_core_modules"
    allowed_modules: list[str] = field(
        default_factory=lambda: ["grammar", "samu", "ledger", "chat"]
    )
    status: ScopeStatus = ScopeStatus.ACTIVE

    def contains(self, module: str) -> bool:
        """Verifica si un módulo está dentro del scope soberano."""
        return module in self.allowed_modules

    def verify(self, module: str) -> None:
        """Lanza ScopeError si el módulo está fuera del perímetro."""
        if self.status != ScopeStatus.ACTIVE:
            raise ScopeError(
                f"[scope] {self.status.value} — operación no permitida."
            )
        if not self.contains(module):
            raise ScopeError(
                f"Módulo '{module}' fuera de [scope] '{self.name}'. "
                f"Permitidos: {self.allowed_modules}"
            )


@dataclass
class Term:
    """
    [term] — horizonte temporal soberano.
    Todo ciclo debe poder cerrar. Sin [term] no hay ciclo válido.
    """
    label: str = "open"
    status: TermStatus = TermStatus.OPEN
    cycle_id: Optional[str] = None

    def is_active(self) -> bool:
        return self.status in (TermStatus.ACTIVE, TermStatus.OPEN)

    def verify(self) -> None:
        """Lanza TermError si el term expiró."""
        if self.status == TermStatus.EXPIRED:
            raise TermError(
                f"[term] '{self.label}' expirado — ciclo cerrado soberanamente."
            )


# ── Cargador desde config/ ────────────────────────────────────────
CONFIG_DIR = Path(__file__).parent.parent / "config"

def load_foundation() -> Foundation:
    """Carga [foundation] desde config/foundation.json."""
    cfg_path = CONFIG_DIR / "foundation.json"
    if not cfg_path.exists():
        return Foundation()  # defaults soberanos
    with open(cfg_path) as f:
        data = json.load(f)
    return Foundation(
        status=FoundationStatus(data.get("status", "OK")),
        identity_verified=data.get("identity_verified", True),
        corpus_accessible=data.get("corpus_accessible", True),
        ledger_available=data.get("ledger_available", True),
        notes=data.get("notes", []),
    )

def load_scope() -> Scope:
    """Carga [scope] desde config/scope.json."""
    cfg_path = CONFIG_DIR / "scope.json"
    if not cfg_path.exists():
        return Scope()
    with open(cfg_path) as f:
        data = json.load(f)
    return Scope(
        name=data.get("name", "IMV_core_modules"),
        allowed_modules=data.get("allowed_modules",
                                  ["grammar", "samu", "ledger", "chat"]),
        status=ScopeStatus(data.get("status", "ACTIVE")),
    )

def load_term() -> Term:
    """Carga [term] desde config/term.json."""
    cfg_path = CONFIG_DIR / "term.json"
    if not cfg_path.exists():
        return Term()
    with open(cfg_path) as f:
        data = json.load(f)
    return Term(
        label=data.get("label", "open"),
        status=TermStatus(data.get("status", "OPEN")),
        cycle_id=data.get("cycle_id"),
    )


# ── Verificación global soberana ─────────────────────────────────
@lru_cache(maxsize=1)
def verify_sovereign_conditions(module: str) -> tuple[Foundation, Scope, Term]:
    """
    Punto de entrada soberano para cualquier operación.
    Verifica [foundation], [scope] y [term] en ese orden.
    Lanza la excepción soberana correspondiente si algo falla.
    Retorna la tripla verificada si todo está OK.
    """
    foundation = load_foundation()
    scope = load_scope()
    term = load_term()

    foundation.verify()   # COMPROMISED detiene todo
    scope.verify(module)  # fuera de scope bloquea
    term.verify()         # term expirado bloquea

    return foundation, scope, term


def verify_sovereign_conditions_with_social(module: str) -> dict:
    """
    Verificación soberana extendida con SOCIAL_COMPONENTS.
    Incluye verificación de SocialComponentsRegistry y scoring completo.
    """
    foundation, scope, term = verify_sovereign_conditions(module)
    
    # Verificación SOCIAL dinámica para evitar circular imports
    social_status = {"status": "unavailable", "active_components": 0, "total_components": 0}
    score = 85  # Base score para foundation OK
    
    try:
        # Import dinámico para evitar circular imports
        from . import social_components
        registry = social_components.SocialComponentsRegistry.get()
        social_report = registry.status_report()
        
        social_status = {
            "status": "active" if social_report["active_components"] > 0 else "inactive",
            "active_components": social_report["active_components"],
            "total_components": social_report["total_components"],
            "registry_status": social_report["registry_status"]
        }
        
        # Ajustar score según estado social
        if social_status["status"] == "active":
            # Bonus por componentes activos
            active_ratio = social_status["active_components"] / social_status["total_components"]
            score += int(active_ratio * 10)  # Máximo +10 puntos
            
            # Verificar estado de componentes críticos
            scheduler = registry.get_component("social_scheduler")
            masking = registry.get_component("social_masking")
            
            if scheduler and scheduler.status.value == "active":
                score += 3  # +3 por scheduler activo
            
            if masking and masking.status.value == "active":
                score += 2  # +2 por masking activo
        
        else:
            score -= 15  # Penalización si social inactivo
            
    except ImportError:
        social_status["status"] = "not_implemented"
        score -= 10  # Penalización por no implementado
    except Exception as e:
        social_status["status"] = "error"
        social_status["error"] = str(e)[:80]
        score -= 20  # Penalización por error
    
    # Ajustar foundation status según resultado social
    if social_status["status"] == "error" or score < 70:
        foundation.status = FoundationStatus.DEGRADED
    elif social_status["status"] == "active" and score >= 95:
        foundation.status = FoundationStatus.OK
    
    # Asegurar score en rango 0-100
    score = max(0, min(100, score))
    
    return {
        "foundation": foundation,
        "scope": scope,
        "term": term,
        "social": social_status,
        "score": score,
        "status": foundation.status.value,
        "details": {
            "foundation_status": foundation.status.value,
            "scope_status": scope.status.value,
            "term_status": term.status.value,
            "social_status": social_status["status"],
            "final_score": score
        }
    }


def verify_sovereign_conditions_complete(module: str) -> dict:
    """
    Verificación soberana completa con CRYPTO + SOCIAL.
    Integración final de Session 1 + Session 2.
    """
    foundation, scope, term = verify_sovereign_conditions(module)
    
    # Verificación CRYPTO
    crypto_status = {"status": "unavailable", "active_seats": 0, "total_seats": 0}
    try:
        from . import crypto_seats
        registry = crypto_seats.CryptoSeatsRegistry.get()
        crypto_report = registry.status_report()
        
        crypto_status = {
            "status": "active" if crypto_report["active_seats"] > 0 else "inactive",
            "active_seats": crypto_report["active_seats"],
            "total_seats": crypto_report["total_seats"],
            "compromised_seats": crypto_report["compromised_seats"]
        }
    except ImportError:
        crypto_status["status"] = "not_implemented"
    except Exception as e:
        crypto_status["status"] = "error"
        crypto_status["error"] = str(e)[:80]
    
    # Verificación SOCIAL
    social_status = {"status": "unavailable", "active_components": 0, "total_components": 0}
    try:
        from . import social_components
        registry = social_components.SocialComponentsRegistry.get()
        social_report = registry.status_report()
        
        social_status = {
            "status": "active" if social_report["active_components"] > 0 else "inactive",
            "active_components": social_report["active_components"],
            "total_components": social_report["total_components"],
            "registry_status": social_report["registry_status"]
        }
    except ImportError:
        social_status["status"] = "not_implemented"
    except Exception as e:
        social_status["status"] = "error"
        social_status["error"] = str(e)[:80]
    
    # Scoring completo
    score = 85  # Base score para foundation OK
    
    # Ajuste por CRYPTO
    if crypto_status["status"] == "active":
        crypto_ratio = crypto_status["active_seats"] / crypto_status["total_seats"]
        score += int(crypto_ratio * 8)  # Máximo +8 puntos
    elif crypto_status["status"] in ["error", "not_implemented"]:
        score -= 10
    
    # Ajuste por SOCIAL
    if social_status["status"] == "active":
        social_ratio = social_status["active_components"] / social_status["total_components"]
        score += int(social_ratio * 7)  # Máximo +7 puntos
    elif social_status["status"] in ["error", "not_implemented"]:
        score -= 8
    
    # Ajustar foundation status según resultado completo
    if score >= 95:
        foundation.status = FoundationStatus.OK
    elif score < 70:
        foundation.status = FoundationStatus.DEGRADED
    
    # Asegurar score en rango 0-100
    score = max(0, min(100, score))
    
    return {
        "foundation": foundation,
        "scope": scope,
        "term": term,
        "crypto": crypto_status,
        "social": social_status,
        "score": score,
        "status": foundation.status.value,
        "details": {
            "foundation_status": foundation.status.value,
            "scope_status": scope.status.value,
            "term_status": term.status.value,
            "crypto_status": crypto_status["status"],
            "social_status": social_status["status"],
            "final_score": score
        }
    }


def verify_sovereign_conditions_with_crypto(module: str) -> dict:
    """
    Verificación soberana extendida con CRYPTO.
    Incluye verificación de CryptoSeatsRegistry y scoring numérico.
    """
    foundation, scope, term = verify_sovereign_conditions(module)
    
    # Verificación CRYPTO dinámica para evitar circular imports
    crypto_status = {"status": "unavailable", "active_seats": 0, "total_seats": 0}
    score = 85  # Base score para foundation OK
    
    try:
        # Import dinámico para evitar circular imports
        from . import crypto_seats
        registry = crypto_seats.CryptoSeatsRegistry.get()
        crypto_report = registry.status_report()
        
        crypto_status = {
            "status": "active" if crypto_report["active_seats"] > 0 else "inactive",
            "active_seats": crypto_report["active_seats"],
            "total_seats": crypto_report["total_seats"],
            "compromised_seats": crypto_report["compromised_seats"]
        }
        
        # Ajustar score según estado CRYPTO
        if crypto_report["compromised_seats"] > 0:
            score -= 30  # Penalización por asientos comprometidos
            foundation.status = FoundationStatus.DEGRADED
        elif crypto_report["active_seats"] < crypto_report["total_seats"] // 2:
            score -= 15  # Penalización por baja actividad
            foundation.status = FoundationStatus.DEGRADED
        else:
            score += 5  # Bonus por CRYPTO saludable
            
    except ImportError:
        # CRYPTO no disponible - degradar pero no comprometer
        crypto_status = {"status": "unavailable", "active_seats": 0, "total_seats": 0}
        score -= 10
        foundation.status = FoundationStatus.DEGRADED
    except Exception as e:
        # Error crítico en CRYPTO
        crypto_status = {"status": "error", "error": str(e), "active_seats": 0, "total_seats": 0}
        score -= 25
        foundation.status = FoundationStatus.DEGRADED
    
    # Asegurar score en rango 0-100
    score = max(0, min(100, score))
    
    return {
        "foundation": foundation,
        "scope": scope,
        "term": term,
        "crypto": crypto_status,
        "score": score,
        "status": foundation.status.value,
        "details": {
            "foundation_status": foundation.status.value,
            "scope_status": scope.status.value,
            "term_status": term.status.value,
            "crypto_status": crypto_status["status"],
            "final_score": score
        }
    }


# ── Config defaults para primer arranque ─────────────────────────
def init_config_defaults() -> None:
    """Crea config/*.json con valores soberanos por defecto si no existen."""
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)

    foundation_cfg = CONFIG_DIR / "foundation.json"
    if not foundation_cfg.exists():
        with open(foundation_cfg, "w") as f:
            json.dump({
                "status": "OK",
                "identity_verified": True,
                "corpus_accessible": True,
                "ledger_available": True,
                "notes": []
            }, f, indent=2)

    scope_cfg = CONFIG_DIR / "scope.json"
    if not scope_cfg.exists():
        with open(scope_cfg, "w") as f:
            json.dump({
                "name": "IMV_core_modules",
                "allowed_modules": ["grammar", "samu", "ledger", "chat"],
                "status": "ACTIVE"
            }, f, indent=2)

    term_cfg = CONFIG_DIR / "term.json"
    if not term_cfg.exists():
        with open(term_cfg, "w") as f:
            json.dump({
                "label": "open",
                "status": "OPEN",
                "cycle_id": None
            }, f, indent=2)


# ── TASK_3.1 — SOVEREIGN MONAD ──────────────────────────────────
from dataclasses import dataclass as _dc
from typing import Any as _Any, Callable as _Cb, Optional as _Opt

@_dc
class SovereignResult:
    """SovereignMonad — MU→KU→WU chain. Short-circuits on ABORT. TASK_3.1"""
    value: _Any; scalar: float; term_active: bool; library: str; error: _Opt[str] = None

    @property
    def is_valid(self) -> bool:
        return self.term_active and self.error is None

    def bind(self, fn: "_Cb[[SovereignResult], SovereignResult]") -> "SovereignResult":
        if not self.is_valid: return self
        try: return fn(self)
        except Exception as e:
            return SovereignResult(value=None, scalar=self.scalar,
                term_active=False, library=self.library, error=f"MONAD_CHAIN_FAIL: {e}")

    @classmethod
    def unit(cls, value: _Any, scalar: float, library: str) -> "SovereignResult":
        return cls(value=value, scalar=scalar, term_active=True, library=library)
