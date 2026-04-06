"""
Session 5 - S1: Agent Registry
Registro centralizado de agentes autónomos.

Sprint 5 Session 1 - Task S5-S1-03
Gestiona ciclo de vida de agentes: registro, estado, métricas.
"""

import sqlite3
import gc
import time
import logging
from pathlib import Path
from typing import Dict, Any, Optional, List, Type
from dataclasses import dataclass, field
from datetime import datetime
from threading import Lock

from IMV.core.agents.base_agent import BaseAgent, AgentStatus


@dataclass
class AgentRegistration:
    """Registro de un agente en el sistema."""
    agent_id: str
    agent_class: str
    db_path: Path
    status: AgentStatus
    registered_at: float
    last_cycle: Optional[float] = None
    cycle_count: int = 0
    error_count: int = 0
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "agent_id": self.agent_id,
            "agent_class": self.agent_class,
            "db_path": str(self.db_path),
            "status": self.status.value,
            "registered_at": self.registered_at,
            "last_cycle": self.last_cycle,
            "cycle_count": self.cycle_count,
            "error_count": self.error_count
        }


class AgentRegistry:
    """
    Registro central de agentes autónomos.
    
    Responsabilidades:
    - Registrar nuevos agentes
    - Monitorear estado de agentes
    - Coordinar ciclos de agentes
    - Agregar métricas globales
    
    LOW_RAM: Persistencia en SQLite, caché limitada en memoria.
    """
    
    _instance: Optional['AgentRegistry'] = None
    _lock: Lock = Lock()
    
    def __new__(cls, *args, **kwargs):
        """Singleton pattern para registro único."""
        if not cls._instance:
            with cls._lock:
                if not cls._instance:
                    cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self, db_path: Optional[Path] = None):
        """
        Inicializar registro de agentes.
        
        Args:
            db_path: Ruta a base de datos del registro
        """
        # Evitar re-inicialización en singleton
        if hasattr(self, '_initialized'):
            return
        
        self.db_path = db_path or Path("agents/registry.db")
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Caché en memoria (limitada)
        self._agents: Dict[str, BaseAgent] = {}
        self._registrations: Dict[str, AgentRegistration] = {}
        self._max_cache_size = 50
        
        # Inicializar DB
        self._init_database()
        
        self._initialized = True
        logging.info("Agent Registry inicializado (LOW_RAM mode)")
        gc.collect()
    
    def _init_database(self) -> None:
        """Inicializar SQLite para registro de agentes."""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        
        # Tabla de registros de agentes
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS agent_registry (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                agent_id TEXT UNIQUE,
                agent_class TEXT,
                db_path TEXT,
                status TEXT,
                registered_at REAL,
                last_cycle REAL,
                cycle_count INTEGER DEFAULT 0,
                error_count INTEGER DEFAULT 0
            )
        """)
        
        # Tabla de métricas globales
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS registry_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp REAL,
                total_agents INTEGER,
                active_agents INTEGER,
                error_count INTEGER
            )
        """)
        
        # Índices
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_agent_id 
            ON agent_registry(agent_id)
        """)
        
        conn.commit()
        conn.close()
        gc.collect()
    
    def register(self, agent: BaseAgent) -> bool:
        """
        Registrar un agente en el sistema.
        
        Args:
            agent: Instancia de agente a registrar
            
        Returns:
            True si se registró exitosamente
        """
        try:
            agent_id = agent.agent_id
            
            # Agregar a caché (limitar tamaño)
            if len(self._agents) >= self._max_cache_size:
                # Remover agente más antiguo no activo
                oldest = None
                for aid, ag in self._agents.items():
                    if ag.status != AgentStatus.RUNNING:
                        oldest = aid
                        break
                if oldest:
                    del self._agents[oldest]
                    gc.collect()
            
            self._agents[agent_id] = agent
            
            # Crear registro
            registration = AgentRegistration(
                agent_id=agent_id,
                agent_class=agent.__class__.__name__,
                db_path=agent.db_path,
                status=agent.status,
                registered_at=time.time()
            )
            self._registrations[agent_id] = registration
            
            # Persistir en SQLite
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            cursor.execute(
                """INSERT OR REPLACE INTO agent_registry 
                   (agent_id, agent_class, db_path, status, registered_at, 
                    last_cycle, cycle_count, error_count)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (registration.agent_id,
                 registration.agent_class,
                 str(registration.db_path),
                 registration.status.value,
                 registration.registered_at,
                 registration.last_cycle,
                 registration.cycle_count,
                 registration.error_count)
            )
            conn.commit()
            conn.close()
            
            logging.info(f"Agente {agent_id} registrado")
            gc.collect()
            return True
            
        except Exception as e:
            logging.error(f"Error registrando agente: {e}")
            return False
    
    def unregister(self, agent_id: str) -> bool:
        """
        Desregistrar un agente.
        
        Args:
            agent_id: ID del agente a remover
            
        Returns:
            True si se desregistró exitosamente
        """
        try:
            # Remover de caché
            if agent_id in self._agents:
                del self._agents[agent_id]
            
            if agent_id in self._registrations:
                del self._registrations[agent_id]
            
            # Actualizar en DB
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE agent_registry SET status = ? WHERE agent_id = ?",
                (AgentStatus.STOPPED.value, agent_id)
            )
            conn.commit()
            conn.close()
            
            logging.info(f"Agente {agent_id} desregistrado")
            gc.collect()
            return True
            
        except Exception as e:
            logging.error(f"Error desregistrando agente {agent_id}: {e}")
            return False
    
    def get_agent(self, agent_id: str) -> Optional[BaseAgent]:
        """
        Obtener agente por ID.
        
        Args:
            agent_id: ID del agente
            
        Returns:
            Instancia del agente o None
        """
        return self._agents.get(agent_id)
    
    def update_status(self, agent_id: str, status: AgentStatus) -> bool:
        """
        Actualizar estado de un agente.
        
        Args:
            agent_id: ID del agente
            status: Nuevo estado
            
        Returns:
            True si se actualizó exitosamente
        """
        try:
            # Actualizar en caché
            if agent_id in self._registrations:
                self._registrations[agent_id].status = status
            
            # Actualizar en DB
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE agent_registry SET status = ? WHERE agent_id = ?",
                (status.value, agent_id)
            )
            conn.commit()
            conn.close()
            
            return True
            
        except Exception as e:
            logging.error(f"Error actualizando estado de {agent_id}: {e}")
            return False
    
    def record_cycle(self, agent_id: str, success: bool = True) -> bool:
        """
        Registrar ciclo completado de un agente.
        
        Args:
            agent_id: ID del agente
            success: Si el ciclo fue exitoso
            
        Returns:
            True si se registró exitosamente
        """
        try:
            now = time.time()
            
            if agent_id in self._registrations:
                reg = self._registrations[agent_id]
                reg.last_cycle = now
                reg.cycle_count += 1
                if not success:
                    reg.error_count += 1
            
            # Actualizar en DB
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            cursor.execute(
                """UPDATE agent_registry 
                   SET last_cycle = ?, cycle_count = cycle_count + 1,
                       error_count = error_count + ?
                   WHERE agent_id = ?""",
                (now, 0 if success else 1, agent_id)
            )
            conn.commit()
            conn.close()
            
            return True
            
        except Exception as e:
            logging.error(f"Error registrando ciclo de {agent_id}: {e}")
            return False
    
    def get_all_agents(self) -> List[AgentRegistration]:
        """
        Obtener todos los agentes registrados.
        
        Returns:
            Lista de registros de agentes
        """
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            cursor.execute(
                """SELECT agent_id, agent_class, db_path, status,
                          registered_at, last_cycle, cycle_count, error_count
                   FROM agent_registry
                   WHERE status != ?
                   ORDER BY registered_at DESC""",
                (AgentStatus.STOPPED.value,)
            )
            rows = cursor.fetchall()
            conn.close()
            
            return [
                AgentRegistration(
                    agent_id=row[0],
                    agent_class=row[1],
                    db_path=Path(row[2]),
                    status=AgentStatus(row[3]),
                    registered_at=row[4],
                    last_cycle=row[5],
                    cycle_count=row[6],
                    error_count=row[7]
                )
                for row in rows
            ]
            
        except Exception as e:
            logging.error(f"Error obteniendo agentes: {e}")
            return []
    
    def list_agents(self) -> Dict[str, Any]:
        """
        Listar todos los agentes como diccionario.
        
        Returns:
            Diccionario con agent_id como key y info como value
        """
        agents = {}
        try:
            for reg in self.get_all_agents():
                agents[reg.agent_id] = {
                    "agent_class": reg.agent_class,
                    "status": reg.status.value,
                    "db_path": str(reg.db_path),
                    "registered_at": reg.registered_at,
                    "last_cycle": reg.last_cycle,
                    "cycle_count": reg.cycle_count,
                    "error_count": reg.error_count
                }
        except Exception as e:
            logging.error(f"Error listando agentes: {e}")
        return agents
    
    def get_active_agents(self) -> List[AgentRegistration]:
        """
        Obtener agentes activos (no detenidos).
        
        Returns:
            Lista de agentes activos
        """
        return [reg for reg in self.get_all_agents() 
                if reg.status in [AgentStatus.IDLE, AgentStatus.RUNNING]]
    
    def get_status_summary(self) -> Dict[str, Any]:
        """
        Obtener resumen de estado de todos los agentes.
        
        Returns:
            Diccionario con resumen de estado
        """
        agents = self.get_all_agents()
        
        status_counts = {}
        for reg in agents:
            status = reg.status.value
            status_counts[status] = status_counts.get(status, 0) + 1
        
        total_cycles = sum(reg.cycle_count for reg in agents)
        total_errors = sum(reg.error_count for reg in agents)
        
        return {
            "total_agents": len(agents),
            "active_agents": len(self.get_active_agents()),
            "status_breakdown": status_counts,
            "total_cycles": total_cycles,
            "total_errors": total_errors,
            "registry_db": str(self.db_path),
            "cached_agents": len(self._agents)
        }
    
    def run_all_cycles(self) -> Dict[str, Any]:
        """
        Ejecutar ciclo de todos los agentes registrados.
        
        Returns:
            Resultados por agente
        """
        results = {}
        
        for agent_id, agent in self._agents.items():
            try:
                result = agent.run_cycle()
                results[agent_id] = result
                
                # Registrar ciclo
                self.record_cycle(agent_id, result.get("success", False))
                
            except Exception as e:
                logging.error(f"Error en ciclo de {agent_id}: {e}")
                results[agent_id] = {"success": False, "error": str(e)}
                self.record_cycle(agent_id, False)
        
        gc.collect()
        return results


# Instancia singleton
_registry_instance: Optional[AgentRegistry] = None


def get_agent_registry() -> AgentRegistry:
    """Obtener instancia singleton del registro de agentes."""
    global _registry_instance
    if _registry_instance is None:
        _registry_instance = AgentRegistry()
    return _registry_instance


# Validación
if __name__ == "__main__":
    print("📋 Agent Registry - SUITE SOBERANA")
    print("=" * 50)
    
    registry = get_agent_registry()
    
    print(f"\nEstado del registro:")
    status = registry.get_status_summary()
    for key, value in status.items():
        print(f"  {key}: {value}")
    
    print("\n✅ Agent Registry listo")
    print("\nUso:")
    print("  from IMV.core.agents.agent_registry import get_agent_registry")
    print("  registry = get_agent_registry()")
    print("  registry.register(agent)")
