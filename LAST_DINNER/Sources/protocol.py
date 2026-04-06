"""
LAST_DINNER Protocol
Protocolo de reunion soberana para Teaching_Agents
SPRINT 7 - S1
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Any
import hashlib
import json


class LDPhase(Enum):
    CLOSED = "CLOSED"
    CONVOCATORIA = "CONVOCATORIA"
    ENSEÑANZA = "ENSEÑANZA"
    SINTESIS = "SINTESIS"
    SEAL = "SEAL"


@dataclass
class Teaching:
    """Contenido enseñado por un agente"""
    agent_alias: str
    domain: str
    knowledge: Dict[str, Any]
    timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat())


@dataclass
class SynthesisDoc:
    """Documento consensuado post-reunion"""
    id: str
    teachings: List[Teaching]
    synthesis: Dict[str, Any]
    consensus: Dict[str, int]  # topic -> nivel de acuerdo (0-100)
    timestamp: str
    seal_hash: Optional[str] = None

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "teachings": [
                {
                    "agent_alias": t.agent_alias,
                    "domain": t.domain,
                    "knowledge": t.knowledge,
                    "timestamp": t.timestamp
                } for t in self.teachings
            ],
            "synthesis": self.synthesis,
            "consensus": self.consensus,
            "timestamp": self.timestamp,
            "seal_hash": self.seal_hash
        }


class LDSession:
    """
    Sesion LAST_DINNER con maquina de estados:
    CLOSED -> CONVOCATORIA -> ENSEÑANZA -> SINTESIS -> SEAL
    """

    def __init__(self, session_id: str, path_id: str, sprint_id: str):
        self.session_id = session_id
        self.path_id = path_id
        self.sprint_id = sprint_id
        self.phase = LDPhase.CLOSED
        self.prerequisites_met = False
        self.agents: List[Dict] = []
        self.teachings: List[Teaching] = []
        self.synthesis: Optional[SynthesisDoc] = None
        self.created_at = datetime.utcnow().isoformat()
        self.seal_hash: Optional[str] = None

    def check_prerequisites(self, agent_sessions: List[Dict]) -> bool:
        """
        Verifica que todos los agentes tengan SEAL_ACTIVE
        de sus sesiones previas antes de abrir LAST_DINNER
        """
        for session in agent_sessions:
            if not session.get("seal"):
                self.prerequisites_met = False
                return False
        self.prerequisites_met = True
        return True

    def open_convocatoria(self, agents: List[Dict]) -> bool:
        """Abre fase CONVOCATORIA si prerequisites estan met"""
        if not self.prerequisites_met:
            return False
        self.phase = LDPhase.CONVOCATORIA
        self.agents = agents
        return True

    def start_teaching(self) -> bool:
        """Pasa a fase ENSEÑANZA"""
        if self.phase != LDPhase.CONVOCATORIA:
            return False
        self.phase = LDPhase.ENSEÑANZA
        return True

    def add_teaching(self, teaching: Teaching) -> None:
        """Agrega enseñanza de un agente"""
        if self.phase == LDPhase.ENSEÑANZA:
            self.teachings.append(teaching)

    def synthesize(self) -> Optional[SynthesisDoc]:
        """
        Fase SINTESIS: genera documento consensuado
        """
        if self.phase != LDPhase.ENSEÑANZA or not self.teachings:
            return None

        # Síntesis simple: merge de conocimiento
        synthesis = {}
        consensus = {}

        for teaching in self.teachings:
            for key, value in teaching.knowledge.items():
                if key not in synthesis:
                    synthesis[key] = []
                synthesis[key].append({
                    "agent": teaching.agent_alias,
                    "value": value
                })
                consensus[key] = consensus.get(key, 0) + 20  # +20% por cada agente

        # Cap consensus a 100
        consensus = {k: min(v, 100) for k, v in consensus.items()}

        self.synthesis = SynthesisDoc(
            id=f"SINTH_{self.session_id}",
            teachings=self.teachings,
            synthesis=synthesis,
            consensus=consensus,
            timestamp=datetime.utcnow().isoformat()
        )

        self.phase = LDPhase.SINTESIS
        return self.synthesis

    def seal(self) -> Optional[str]:
        """
        Fase SEAL: genera hash inmutable del documento
        """
        if self.phase != LDPhase.SINTESIS or not self.synthesis:
            return None

        data = json.dumps(self.synthesis.to_dict(), sort_keys=True)
        self.seal_hash = hashlib.sha256(data.encode()).hexdigest()[:16]
        self.synthesis.seal_hash = self.seal_hash
        self.phase = LDPhase.SEAL
        return self.seal_hash

    def to_dict(self) -> dict:
        return {
            "session_id": self.session_id,
            "path_id": self.path_id,
            "sprint_id": self.sprint_id,
            "phase": self.phase.value,
            "prerequisites_met": self.prerequisites_met,
            "agents_count": len(self.agents),
            "teachings_count": len(self.teachings),
            "synthesis_id": self.synthesis.id if self.synthesis else None,
            "seal_hash": self.seal_hash,
            "created_at": self.created_at
        }


class TeachingAgent:
    """
    Rol que cualquier agente puede asumir en LAST_DINNER
    """

    def __init__(self, alias: str, domain: str, knowledge_base: Dict[str, Any]):
        self.alias = alias
        self.domain = domain
        self.knowledge_base = knowledge_base
        self.seal_active = False

    def teach(self) -> Teaching:
        """Expone domain knowledge como JSON estructurado"""
        return Teaching(
            agent_alias=self.alias,
            domain=self.domain,
            knowledge=self.knowledge_base
        )

    def verify_seal(self) -> bool:
        """Verifica que el agente tiene SEAL activo"""
        return self.seal_active


# Instancia global para uso por worker/API
_active_sessions: Dict[str, LDSession] = {}


def get_or_create_session(session_id: str, path_id: str, sprint_id: str) -> LDSession:
    """Factory para sesiones LAST_DINNER"""
    if session_id not in _active_sessions:
        _active_sessions[session_id] = LDSession(session_id, path_id, sprint_id)
    return _active_sessions[session_id]


def get_session_status(session_id: str) -> Optional[dict]:
    """Estado de una sesion para el API"""
    session = _active_sessions.get(session_id)
    if session:
        return session.to_dict()
    return {"phase": "CLOSED", "prerequisites_met": False}


def list_agents() -> List[dict]:
    """Lista agentes disponibles (stub - conectar con Supabase luego)"""
    return [
        {"alias": "corpus_indexer", "status": "IDLE", "seal_active": True},
        {"alias": "scheduler_master", "status": "ACTIVE", "seal_active": True},
    ]
