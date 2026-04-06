"""
LAST_DINNER — Protocolo soberano de sesión final · Sprint 2
Alias: LSDNR_SOBERANO · stdlib-only
"""
from last_dinner.core import LastDinner, LDSession, LDEvent, LSDNR_ALIAS, LSDNR_VERSION
from last_dinner.protocol import LDProtocol
from last_dinner.theater import LDTheaterRunner

__all__ = [
    "LastDinner", "LDSession", "LDEvent",
    "LDProtocol", "LDTheaterRunner",
    "LSDNR_ALIAS", "LSDNR_VERSION",
]
