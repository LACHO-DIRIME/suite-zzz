"""
SovereignScheduler
SPRINT 7 - S2
PATH × SPRINT × SESSION
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Callable
from enum import Enum
import json


class SessionStatus(Enum):
    INIT = "INIT"
    WORKING = "WORKING"
    SEAL = "SEAL"
    DONE = "DONE"
    ERROR = "ERROR"


@dataclass
class Path:
    """
    PATH: Objetivo, recursos, criterios, agentes elegibles
    """
    path_id: str
    objective: str
    resources: Dict[str, Any]  # cpu, memory, tiempo_max
    criteria: Dict[str, Any]   # condiciones de exito
    eligible_agents: List[str] # aliases permitidos
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())


@dataclass
class Sprint:
    """
    SPRINT: Periodo de trabajo con inicio/fin fijos
    """
    sprint_id: str
    name: str
    start_date: str
    end_date: str
    paths: List[str] = field(default_factory=list)  # path_ids
    status: str = "PLANNED"  # PLANNED, ACTIVE, COMPLETED, SEALED


@dataclass
class Session:
    """
    SESSION: Instancia concreta de ejecucion
    """
    session_id: str
    path_id: str
    sprint_id: str
    agent_alias: str
    status: SessionStatus = SessionStatus.INIT
    result: Optional[Dict] = None
    seal_hash: Optional[str] = None
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    completed_at: Optional[str] = None


class SovereignScheduler:
    """
    Scheduler soberano que gestiona PATH × SPRINT × SESSION
    """

    def __init__(self):
        self.paths: Dict[str, Path] = {}
        self.sprints: Dict[str, Sprint] = {}
        self.sessions: Dict[str, Session] = {}
        self.agents: Dict[str, Any] = {}  # agent instances
        self._callbacks: Dict[str, List[Callable]] = {}

    def register_path(self, path: Path) -> None:
        """Registra un nuevo PATH"""
        self.paths[path.path_id] = path

    def register_sprint(self, sprint: Sprint) -> None:
        """Registra un nuevo SPRINT"""
        self.sprints[sprint.sprint_id] = sprint

    def start_sprint(self, sprint_id: str) -> bool:
        """Activa un sprint"""
        if sprint_id not in self.sprints:
            return False
        self.sprints[sprint_id].status = "ACTIVE"
        return True

    def create_session(self, path_id: str, sprint_id: str, agent_alias: str) -> Optional[Session]:
        """
        Crea una SESSION si el agente es elegible para el PATH
        """
        path = self.paths.get(path_id)
        if not path:
            return None

        if agent_alias not in path.eligible_agents:
            return None  # GATE: agente no autorizado

        session_id = f"SES_{path_id}_{sprint_id}_{agent_alias}_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"

        session = Session(
            session_id=session_id,
            path_id=path_id,
            sprint_id=sprint_id,
            agent_alias=agent_alias
        )

        self.sessions[session_id] = session
        return session

    def run_session(self, session_id: str, task_func: Callable, *args, **kwargs) -> bool:
        """
        Ejecuta una session con ciclo de vida: INIT → WORKING → SEAL → DONE
        """
        session = self.sessions.get(session_id)
        if not session:
            return False

        # Verificar recursos (overflow prevention)
        path = self.paths.get(session.path_id)
        if path and not self._check_resources(path):
            session.status = SessionStatus.ERROR
            return False

        # WORKING
        session.status = SessionStatus.WORKING
        try:
            result = task_func(*args, **kwargs)
            session.result = {"success": True, "data": result}
        except Exception as e:
            session.result = {"success": False, "error": str(e)}
            session.status = SessionStatus.ERROR
            return False

        # SEAL
        session.status = SessionStatus.SEAL
        session.seal_hash = self._generate_seal(session)

        # DONE
        session.status = SessionStatus.DONE
        session.completed_at = datetime.utcnow().isoformat()

        # Trigger callbacks
        self._trigger_callbacks("session_complete", session)

        return True

    def _check_resources(self, path: Path) -> bool:
        """Verifica que no haya overflow de recursos"""
        # Stub - conectar con monitoreo real
        return True

    def _generate_seal(self, session: Session) -> str:
        """Genera hash de seal para la session"""
        import hashlib
        data = f"{session.session_id}:{session.agent_alias}:{session.completed_at}"
        return hashlib.sha256(data.encode()).hexdigest()[:16]

    def _trigger_callbacks(self, event: str, session: Session) -> None:
        """Ejecuta callbacks registrados"""
        for cb in self._callbacks.get(event, []):
            try:
                cb(session)
            except Exception:
                pass

    def on(self, event: str, callback: Callable) -> None:
        """Registra callback para eventos"""
        if event not in self._callbacks:
            self._callbacks[event] = []
        self._callbacks[event].append(callback)

    def get_agents_status(self) -> List[dict]:
        """Estado de todos los agentes/sessions activas"""
        return [
            {
                "id": s.session_id,
                "agent": s.agent_alias,
                "path": s.path_id,
                "sprint": s.sprint_id,
                "phase": s.status.value,
                "seal": s.seal_hash
            }
            for s in self.sessions.values()
        ]

    def to_dict(self) -> dict:
        return {
            "paths_count": len(self.paths),
            "sprints_count": len(self.sprints),
            "sessions_count": len(self.sessions),
            "active_agents": len(set(s.agent_alias for s in self.sessions.values()))
        }


# Instancia global
_scheduler = SovereignScheduler()


def get_scheduler() -> SovereignScheduler:
    """Singleton del scheduler"""
    return _scheduler
