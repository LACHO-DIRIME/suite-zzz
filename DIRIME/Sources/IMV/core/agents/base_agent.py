"""
Session 5 - S1: Base Agent
Clase abstracta base para agentes autónomos LLM.

Sprint 5 Session 1 - Task S5-S1-02
LOW_RAM: Sin estado pesado en memoria, persistencia SQLite.
"""

import sqlite3
import gc
import time
import logging
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime

from IMV.core.llm_service import LLMService, LLMResponse, LLMProvider


class AgentStatus(Enum):
    """Estados posibles de un agente."""
    IDLE = "idle"
    RUNNING = "running"
    PAUSED = "paused"
    ERROR = "error"
    STOPPED = "stopped"


@dataclass
class AgentObservation:
    """Observación del entorno por un agente."""
    timestamp: float
    sensor_data: Dict[str, Any]
    context: str
    priority: int = 5  # 1-10, 10 = crítico
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "timestamp": self.timestamp,
            "sensor_data": self.sensor_data,
            "context": self.context,
            "priority": self.priority
        }


@dataclass
class AgentAction:
    """Acción ejecutada por un agente."""
    action_type: str
    target: str
    parameters: Dict[str, Any]
    timestamp: float
    llm_reasoning: str = ""
    confidence: float = 0.5
    executed: bool = False
    result: Optional[Dict[str, Any]] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "action_type": self.action_type,
            "target": self.target,
            "parameters": self.parameters,
            "timestamp": self.timestamp,
            "llm_reasoning": self.llm_reasoning,
            "confidence": self.confidence,
            "executed": self.executed,
            "result": self.result
        }


class BaseAgent(ABC):
    """
    Agente autónomo base. LOW_RAM: sin estado pesado en RAM.
    
    Sprint 5 Session 1 - Arquitectura de agentes LLM.
    
    Responsabilidades:
    - Observar el entorno (sensor_data)
    - Analizar usando LLM (analyze)
    - Actuar basado en análisis (act)
    - Persistir estado en SQLite
    
    Attributes:
        agent_id: Identificador único del agente
        db_path: Ruta a base de datos SQLite propia
        _llm: Servicio LLM (lazy init)
        status: Estado actual del agente
    """
    
    agent_id: str = "base_agent"
    db_path: Path = Path("agents/base_agent.db")
    _llm: Optional[LLMService] = None  # lazy init
    
    def __init__(self, db_dir: Optional[Path] = None):
        """
        Inicializar agente base.
        
        Args:
            db_dir: Directorio para base de datos (default: agents/)
        """
        if db_dir:
            self.db_path = db_dir / f"{self.agent_id}.db"
        else:
            self.db_path = Path(f"agents/{self.agent_id}.db")
        
        # Asegurar directorio existe
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Estado del agente
        self.status = AgentStatus.IDLE
        self._cycle_count = 0
        self._last_error: Optional[str] = None
        
        # Inicializar base de datos
        self._init_database()
        
        logging.info(f"Agente {self.agent_id} inicializado (LOW_RAM mode)")
        gc.collect()
    
    def _init_database(self) -> None:
        """Inicializar SQLite para persistencia de estado."""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        
        # Tabla de observaciones
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS observations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp REAL,
                sensor_data TEXT,
                context TEXT,
                priority INTEGER
            )
        """)
        
        # Tabla de acciones
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS actions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp REAL,
                action_type TEXT,
                target TEXT,
                parameters TEXT,
                llm_reasoning TEXT,
                confidence REAL,
                executed INTEGER,
                result TEXT
            )
        """)
        
        # Tabla de métricas del agente
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS agent_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp REAL,
                cycle_count INTEGER,
                status TEXT,
                error TEXT
            )
        """)
        
        conn.commit()
        conn.close()
        gc.collect()
    
    def _get_llm(self) -> LLMService:
        """Obtener servicio LLM (lazy initialization)."""
        if self._llm is None:
            self._llm = LLMService()
            logging.info(f"[{self.agent_id}] LLM Service inicializado")
        return self._llm
    
    @abstractmethod
    def analyze(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analizar el contexto usando LLM.
        
        Args:
            context: Datos del entorno a analizar
            
        Returns:
            Diccionario con análisis y recomendaciones
        """
        pass
    
    @abstractmethod
    def act(self, analysis: Dict[str, Any]) -> AgentAction:
        """
        Ejecutar acción basada en el análisis.
        
        Args:
            analysis: Resultado del análisis
            
        Returns:
            Acción ejecutada
        """
        pass
    
    def _gather_context(self) -> Dict[str, Any]:
        """
        Recolectar contexto del entorno.
        Override en subclases para sensores específicos.
        
        Returns:
            Diccionario con datos del entorno
        """
        return {
            "timestamp": time.time(),
            "agent_id": self.agent_id,
            "status": self.status.value,
            "cycle": self._cycle_count
        }
    
    def _persist_observation(self, observation: AgentObservation) -> None:
        """Persistir observación en SQLite."""
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            cursor.execute(
                """INSERT INTO observations 
                   (timestamp, sensor_data, context, priority)
                   VALUES (?, ?, ?, ?)""",
                (observation.timestamp,
                 str(observation.sensor_data),
                 observation.context,
                 observation.priority)
            )
            conn.commit()
            conn.close()
            gc.collect()
        except Exception as e:
            logging.error(f"[{self.agent_id}] Error persistiendo observación: {e}")
    
    def _persist_action(self, action: AgentAction) -> None:
        """Persistir acción en SQLite."""
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            cursor.execute(
                """INSERT INTO actions 
                   (timestamp, action_type, target, parameters, 
                    llm_reasoning, confidence, executed, result)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (action.timestamp,
                 action.action_type,
                 action.target,
                 str(action.parameters),
                 action.llm_reasoning,
                 action.confidence,
                 int(action.executed),
                 str(action.result) if action.result else None)
            )
            conn.commit()
            conn.close()
            gc.collect()
        except Exception as e:
            logging.error(f"[{self.agent_id}] Error persistiendo acción: {e}")
    
    def _update_metrics(self) -> None:
        """Actualizar métricas del agente."""
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            cursor.execute(
                """INSERT INTO agent_metrics 
                   (timestamp, cycle_count, status, error)
                   VALUES (?, ?, ?, ?)""",
                (time.time(),
                 self._cycle_count,
                 self.status.value,
                 self._last_error)
            )
            conn.commit()
            conn.close()
            gc.collect()
        except Exception as e:
            logging.error(f"[{self.agent_id}] Error actualizando métricas: {e}")
    
    def run_cycle(self) -> Dict[str, Any]:
        """
        Ejecutar un ciclo completo: gather → analyze → act → persist.
        
        Returns:
            Resultado del ciclo
        """
        start_time = time.time()
        
        try:
            self.status = AgentStatus.RUNNING
            
            # 1. Gather context
            ctx = self._gather_context()
            
            # 2. Create observation
            observation = AgentObservation(
                timestamp=time.time(),
                sensor_data=ctx,
                context=f"Ciclo {self._cycle_count}",
                priority=5
            )
            self._persist_observation(observation)
            
            # 3. Analyze (con LLM)
            analysis = self.analyze(ctx)
            
            # 4. Act
            action = self.act(analysis)
            # Handle both AgentAction objects and dicts
            if isinstance(action, dict):
                # Convert dict to AgentAction if needed
                action_dict = {k: v for k, v in action.items() if k != 'cycle'}
                action_dict['timestamp'] = time.time()
                action = AgentAction(**action_dict)
            else:
                action.timestamp = time.time()
            self._persist_action(action)
            
            # 5. Update metrics
            self._cycle_count += 1
            self._update_metrics()
            
            self.status = AgentStatus.IDLE
            self._last_error = None
            
            elapsed = time.time() - start_time
            
            gc.collect()
            
            return {
                "success": True,
                "cycle": self._cycle_count,
                "elapsed_seconds": elapsed,
                "action": action.to_dict(),
                "analysis": analysis
            }
            
        except Exception as e:
            self.status = AgentStatus.ERROR
            self._last_error = str(e)
            self._update_metrics()
            logging.error(f"[{self.agent_id}] Error en ciclo: {e}")
            gc.collect()
            return {
                "success": False,
                "cycle": self._cycle_count,
                "error": str(e)
            }
    
    def get_status(self) -> Dict[str, Any]:
        """Obtener estado actual del agente."""
        return {
            "agent_id": self.agent_id,
            "status": self.status.value,
            "cycle_count": self._cycle_count,
            "db_path": str(self.db_path),
            "last_error": self._last_error
        }
    
    def get_metrics(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Obtener métricas históricas del agente."""
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            cursor.execute(
                """SELECT timestamp, cycle_count, status, error 
                   FROM agent_metrics 
                   ORDER BY timestamp DESC 
                   LIMIT ?""",
                (limit,)
            )
            rows = cursor.fetchall()
            conn.close()
            
            return [
                {
                    "timestamp": row[0],
                    "cycle_count": row[1],
                    "status": row[2],
                    "error": row[3]
                }
                for row in rows
            ]
        except Exception as e:
            logging.error(f"[{self.agent_id}] Error obteniendo métricas: {e}")
            return []


# Validación
if __name__ == "__main__":
    print("🤖 Base Agent - SUITE SOBERANA")
    print("=" * 50)
    print("\nClase abstracta BaseAgent definida.")
    print("Usar como base para SecurityAgent, OptimizationAgent, etc.")
    print("\nCaracterísticas LOW_RAM:")
    print("  - Persistencia SQLite por agente")
    print("  - Lazy init de LLM Service")
    print("  - GC forzado después de cada ciclo")
    print("\n✅ Base Agent listo para extender")
