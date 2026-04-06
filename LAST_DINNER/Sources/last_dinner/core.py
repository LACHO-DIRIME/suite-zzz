"""
LAST_DINNER/last_dinner/core.py
Motor central del protocolo LAST_DINNER.
Sprint 2: open_session + record_event + seal + get_report.
stdlib-only: hashlib, time, dataclasses, json.
"""
import hashlib, time, json
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any

LSDNR_VERSION = "0.1.0-sprint2"
LSDNR_ALIAS   = "LSDNR_SOBERANO"

@dataclass
class LDEvent:
    event_id: str
    session_id: str
    ts: float
    event_type: str
    payload: Dict[str, Any] = field(default_factory=dict)
    sealed: bool = False

    def to_dict(self) -> dict:
        return {
            "event_id":   self.event_id,
            "session_id": self.session_id,
            "ts":         self.ts,
            "event_type": self.event_type,
            "payload":    self.payload,
            "sealed":     self.sealed,
        }

@dataclass
class LDSession:
    id: str
    user_alias: str
    opened_at: float
    sealed_at: Optional[float] = None
    events: List[LDEvent] = field(default_factory=list)
    seal_hash: str = ""
    active: bool = True

    def is_sealed(self) -> bool:
        return bool(self.seal_hash)

    def event_count(self) -> int:
        return len(self.events)

    def to_dict(self) -> dict:
        return {
            "id":         self.id,
            "user_alias": self.user_alias,
            "opened_at":  self.opened_at,
            "sealed_at":  self.sealed_at,
            "events":     len(self.events),
            "sealed":     self.is_sealed(),
            "seal_hash":  self.seal_hash[:16] + "..." if self.seal_hash else "",
            "active":     self.active,
        }

class LastDinner:
    """
    Motor LAST_DINNER soberano.
    Alias: LSDNR_SOBERANO
    stdlib-only.
    """
    def __init__(self):
        self._sessions: Dict[str, LDSession] = {}
        self._counter: int = 0

    def open_session(self, user_alias: str) -> LDSession:
        """Abre una sesión LAST_DINNER."""
        self._counter += 1
        sid = hashlib.sha256(
            f"LSDNR:{user_alias}:{time.time()}:{self._counter}".encode()
        ).hexdigest()[:24]
        session = LDSession(id=sid, user_alias=user_alias, opened_at=time.time())
        self._sessions[sid] = session
        return session

    def record_event(self, session_id: str, event_type: str,
                     payload: dict = None) -> Optional[LDEvent]:
        """Registra un evento en la sesión. Falla silenciosa si ya sellada."""
        session = self._sessions.get(session_id)
        if not session or session.is_sealed():
            return None
        self._counter += 1
        eid = hashlib.sha256(
            f"{session_id}:{event_type}:{time.time()}:{self._counter}".encode()
        ).hexdigest()[:20]
        event = LDEvent(
            event_id=eid,
            session_id=session_id,
            ts=time.time(),
            event_type=event_type,
            payload=payload or {},
        )
        session.events.append(event)
        return event

    def seal(self, session_id: str) -> Optional[str]:
        """
        Sella la sesión. Genera hash soberano de todos los eventos.
        Una vez sellada, no acepta más eventos.
        """
        session = self._sessions.get(session_id)
        if not session or session.is_sealed():
            return None
        # Hash soberano: sha256 de todos los eventos serializados
        events_str = json.dumps(
            [e.to_dict() for e in session.events],
            sort_keys=True
        )
        seal_hash = hashlib.sha256(
            f"LSDNR:SEAL:{session_id}:{events_str}".encode()
        ).hexdigest()
        session.seal_hash = seal_hash
        session.sealed_at = time.time()
        session.active = False
        for event in session.events:
            event.sealed = True
        return seal_hash

    def get_report(self, session_id: str) -> Optional[dict]:
        """Retorna reporte completo de la sesión."""
        session = self._sessions.get(session_id)
        if not session:
            return None
        return {
            "session":   session.to_dict(),
            "events":    [e.to_dict() for e in session.events],
            "component": LSDNR_ALIAS,
            "version":   LSDNR_VERSION,
        }

    def get_session(self, session_id: str) -> Optional[LDSession]:
        return self._sessions.get(session_id)

    def list_sessions(self, only_sealed: bool = False) -> List[dict]:
        sessions = list(self._sessions.values())
        if only_sealed:
            sessions = [s for s in sessions if s.is_sealed()]
        return [s.to_dict() for s in sessions]

    def status(self) -> dict:
        total  = len(self._sessions)
        sealed = sum(1 for s in self._sessions.values() if s.is_sealed())
        return {
            "component":       LSDNR_ALIAS,
            "version":         LSDNR_VERSION,
            "total_sessions":  total,
            "sealed_sessions": sealed,
            "active_sessions": total - sealed,
        }
