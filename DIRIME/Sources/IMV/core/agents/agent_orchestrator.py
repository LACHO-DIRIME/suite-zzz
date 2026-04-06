"""
Session 5 - S1: Agent Orchestrator
Coordinador multi-agente para SUITE SOBERANA.

Sprint 5 Session 1 - Task S5-S1-25
Gestiona ciclo de vida, comunicación y dashboard de agentes.
"""

import sqlite3
import gc
import time
import logging
import threading
from pathlib import Path
from typing import Dict, Any, Optional, List, Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

from IMV.core.agents.base_agent import BaseAgent, AgentStatus
from IMV.core.agents.agent_registry import get_agent_registry, AgentRegistration


class OrchestratorStatus(Enum):
    """Estados del orquestador."""
    STOPPED = "stopped"
    STARTING = "starting"
    RUNNING = "running"
    PAUSED = "paused"
    ERROR = "error"


@dataclass
class AgentInstance:
    """Instancia de agente gestionada por el orquestador."""
    agent: BaseAgent
    registration: AgentRegistration
    started_at: Optional[float] = None
    last_cycle: Optional[float] = None
    cycle_count: int = 0
    error_count: int = 0
    thread: Optional[threading.Thread] = None
    stop_event: Optional[threading.Event] = None


class AgentOrchestrator:
    """
    Orquestador de agentes autónomos.
    
    Sprint 5 Session 1 - Task S5-S1-25, S5-S1-26, S5-S1-27
    
    Responsabilidades:
    - Gestión de ciclo de vida de agentes (S5-S1-26)
    - Comunicación inter-agente (S5-S1-27)
    - Dashboard de estado
    - Coordinación de ciclos
    
    LOW_RAM: Persistencia SQLite, threads daemon, GC forzado.
    """
    
    def __init__(self, db_path: Optional[Path] = None):
        """
        Inicializar orquestador.
        
        Args:
            db_path: Ruta a base de datos del orquestador
        """
        self.db_path = db_path or Path("agents/orchestrator.db")
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        
        self.registry = get_agent_registry()
        self.agents: Dict[str, AgentInstance] = {}
        self.status = OrchestratorStatus.STOPPED
        
        # Configuración
        self.default_cycle_interval = 60.0  # segundos
        self.max_concurrent_agents = 10
        
        # Event bus para comunicación inter-agente (S5-S1-27)
        self._event_handlers: Dict[str, List[Callable]] = {}
        self._event_lock = threading.Lock()
        
        # Inicializar base de datos
        self._init_database()
        
        logging.info("Agent Orchestrator inicializado")
        gc.collect()
    
    def _init_database(self) -> None:
        """Inicializar SQLite para el orquestador."""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        
        # Tabla de instancias de agentes
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS orchestrator_agents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                agent_id TEXT UNIQUE,
                started_at REAL,
                status TEXT,
                cycle_count INTEGER DEFAULT 0,
                error_count INTEGER DEFAULT 0,
                config TEXT
            )
        """)
        
        # Tabla de eventos inter-agente
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS agent_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp REAL,
                event_type TEXT,
                source_agent TEXT,
                target_agent TEXT,
                payload TEXT
            )
        """)
        
        # Tabla de métricas del orquestador
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS orchestrator_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp REAL,
                total_agents INTEGER,
                active_agents INTEGER,
                cycles_total INTEGER,
                errors_total INTEGER
            )
        """)
        
        conn.commit()
        conn.close()
        gc.collect()
    
    # ========== Task S5-S1-26: Gestión de ciclo de vida ==========
    
    def register_agent(
        self,
        agent: BaseAgent,
        auto_start: bool = False,
        cycle_interval: Optional[float] = None
    ) -> bool:
        """
        Registrar un agente en el orquestador.
        
        Args:
            agent: Instancia de agente a registrar
            auto_start: Iniciar automáticamente después de registrar
            cycle_interval: Intervalo entre ciclos (segundos)
            
        Returns:
            True si se registró exitosamente
        """
        try:
            agent_id = agent.agent_id
            
            # Verificar límite de agentes
            if len(self.agents) >= self.max_concurrent_agents:
                logging.error(f"[{agent_id}] Límite de agentes alcanzado ({self.max_concurrent_agents})")
                return False
            
            # Registrar en el registro central
            if not self.registry.register(agent):
                return False
            
            # Crear instancia
            instance = AgentInstance(
                agent=agent,
                registration=self.registry._registrations.get(agent_id),
                started_at=None,
                last_cycle=None,
                cycle_count=0,
                error_count=0
            )
            
            self.agents[agent_id] = instance
            
            # Persistir en DB
            self._persist_agent_registration(agent_id, cycle_interval)
            
            logging.info(f"[{agent_id}] Agente registrado en orquestador")
            
            # Auto-start si se solicita
            if auto_start:
                self.start_agent(agent_id, cycle_interval)
            
            gc.collect()
            return True
            
        except Exception as e:
            logging.error(f"Error registrando agente: {e}")
            return False
    
    def unregister_agent(self, agent_id: str) -> bool:
        """
        Desregistrar un agente del orquestador.
        
        Args:
            agent_id: ID del agente a remover
            
        Returns:
            True si se desregistró exitosamente
        """
        try:
            if agent_id not in self.agents:
                logging.warning(f"[{agent_id}] Agente no registrado en orquestador")
                return False
            
            # Detener si está corriendo
            self.stop_agent(agent_id)
            
            # Remover de caché
            del self.agents[agent_id]
            
            # Desregistrar del registro central
            self.registry.unregister(agent_id)
            
            # Actualizar en DB
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            cursor.execute(
                "DELETE FROM orchestrator_agents WHERE agent_id = ?",
                (agent_id,)
            )
            conn.commit()
            conn.close()
            
            logging.info(f"[{agent_id}] Agente desregistrado del orquestador")
            gc.collect()
            return True
            
        except Exception as e:
            logging.error(f"Error desregistrando agente {agent_id}: {e}")
            return False
    
    def start_agent(self, agent_id: str, cycle_interval: Optional[float] = None) -> bool:
        """
        Iniciar un agente registrado.
        
        Args:
            agent_id: ID del agente a iniciar
            cycle_interval: Intervalo entre ciclos (None = usar default)
            
        Returns:
            True si se inició exitosamente
        """
        try:
            if agent_id not in self.agents:
                logging.error(f"[{agent_id}] Agente no registrado")
                return False
            
            instance = self.agents[agent_id]
            
            if instance.thread and instance.thread.is_alive():
                logging.warning(f"[{agent_id}] Agente ya está corriendo")
                return False
            
            # Crear eventos de control
            instance.stop_event = threading.Event()
            interval = cycle_interval or self.default_cycle_interval
            
            # Crear thread
            def _agent_worker():
                """Worker thread para el agente."""
                logging.info(f"[{agent_id}] Thread iniciado (intervalo: {interval}s)")
                
                while not instance.stop_event.is_set():
                    try:
                        # Ejecutar ciclo
                        result = instance.agent.run_cycle()
                        instance.last_cycle = time.time()
                        instance.cycle_count += 1
                        
                        if result.get("success"):
                            # Emitir evento de ciclo completado
                            self._emit_event(
                                "cycle_completed",
                                source=agent_id,
                                payload=result
                            )
                        else:
                            instance.error_count += 1
                            self._emit_event(
                                "cycle_error",
                                source=agent_id,
                                payload={"error": result.get("error")}
                            )
                        
                        # Persistir métricas
                        self._persist_agent_cycle(agent_id, result)
                        
                    except Exception as e:
                        logging.error(f"[{agent_id}] Error en ciclo: {e}")
                        instance.error_count += 1
                    
                    # Esperar intervalo
                    instance.stop_event.wait(timeout=interval)
                
                logging.info(f"[{agent_id}] Thread detenido. Ciclos: {instance.cycle_count}")
            
            instance.thread = threading.Thread(
                target=_agent_worker,
                name=f"agent_{agent_id}",
                daemon=True
            )
            
            instance.started_at = time.time()
            instance.thread.start()
            
            # Actualizar estado
            instance.registration.status = AgentStatus.RUNNING
            self.registry.update_status(agent_id, AgentStatus.RUNNING)
            
            logging.info(f"[{agent_id}] Agente iniciado")
            gc.collect()
            return True
            
        except Exception as e:
            logging.error(f"Error iniciando agente {agent_id}: {e}")
            return False
    
    def stop_agent(self, agent_id: str, timeout: float = 5.0) -> bool:
        """
        Detener un agente.
        
        Args:
            agent_id: ID del agente a detener
            timeout: Tiempo máximo de espera (segundos)
            
        Returns:
            True si se detuvo exitosamente
        """
        try:
            if agent_id not in self.agents:
                return False
            
            instance = self.agents[agent_id]
            
            if not instance.thread or not instance.thread.is_alive():
                return True  # Ya está detenido
            
            # Señalizar stop
            if instance.stop_event:
                instance.stop_event.set()
            
            # Esperar a que termine
            instance.thread.join(timeout=timeout)
            
            if instance.thread.is_alive():
                logging.warning(f"[{agent_id}] El thread no respondió a la señal de stop")
            
            # Actualizar estado
            instance.registration.status = AgentStatus.STOPPED
            self.registry.update_status(agent_id, AgentStatus.STOPPED)
            
            logging.info(f"[{agent_id}] Agente detenido")
            gc.collect()
            return True
            
        except Exception as e:
            logging.error(f"Error deteniendo agente {agent_id}: {e}")
            return False
    
    def pause_agent(self, agent_id: str) -> bool:
        """Pausar un agente temporalmente."""
        # Implementación simplificada - detener y marcar como pausado
        if self.stop_agent(agent_id):
            self.registry.update_status(agent_id, AgentStatus.PAUSED)
            return True
        return False
    
    def resume_agent(self, agent_id: str) -> bool:
        """Reanudar un agente pausado."""
        return self.start_agent(agent_id)
    
    # ========== Task S5-S1-27: Comunicación inter-agente ==========
    
    def _emit_event(
        self,
        event_type: str,
        source: str,
        target: Optional[str] = None,
        payload: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        Emitir un evento a los handlers registrados.
        
        Args:
            event_type: Tipo de evento
            source: Agente que emite el evento
            target: Agente destino (None = broadcast)
            payload: Datos del evento
        """
        event = {
            "timestamp": time.time(),
            "type": event_type,
            "source": source,
            "target": target,
            "payload": payload or {}
        }
        
        # Persistir evento
        self._persist_event(event)
        
        # Notificar handlers
        with self._event_lock:
            handlers = self._event_handlers.get(event_type, [])
            for handler in handlers:
                try:
                    handler(event)
                except Exception as e:
                    logging.error(f"Error en event handler: {e}")
        
        # Si es dirigido a un agente específico, notificarlo
        if target and target in self.agents:
            # Aquí se podría implementar una cola de mensajes por agente
            pass
    
    def register_event_handler(
        self,
        event_type: str,
        handler: Callable[[Dict[str, Any]], None]
    ) -> None:
        """
        Registrar un handler para un tipo de evento.
        
        Args:
            event_type: Tipo de evento a escuchar
            handler: Función callback que recibe el evento
        """
        with self._event_lock:
            if event_type not in self._event_handlers:
                self._event_handlers[event_type] = []
            self._event_handlers[event_type].append(handler)
    
    def broadcast_message(
        self,
        source_agent: str,
        message: str,
        message_type: str = "info",
        target_agents: Optional[List[str]] = None
    ) -> bool:
        """
        Enviar mensaje a otros agentes.
        
        Args:
            source_agent: Agente que envía el mensaje
            message: Contenido del mensaje
            message_type: Tipo de mensaje
            target_agents: Lista de destinatarios (None = todos)
            
        Returns:
            True si se envió exitosamente
        """
        payload = {
            "message": message,
            "message_type": message_type,
            "source": source_agent
        }
        
        if target_agents:
            # Enviar a agentes específicos
            for target in target_agents:
                self._emit_event("agent_message", source_agent, target, payload)
        else:
            # Broadcast
            self._emit_event("agent_message", source_agent, None, payload)
        
        return True
    
    # ========== Dashboard y métricas ==========
    
    def get_dashboard(self) -> Dict[str, Any]:
        """
        Obtener dashboard del estado de todos los agentes.
        
        Returns:
            Diccionario con información del dashboard
        """
        agents_info = []
        
        for agent_id, instance in self.agents.items():
            agent_status = instance.agent.get_status()
            
            info = {
                "agent_id": agent_id,
                "status": agent_status.get("status", "unknown"),
                "cycle_count": instance.cycle_count,
                "error_count": instance.error_count,
                "last_cycle": instance.last_cycle,
                "started_at": instance.started_at,
                "is_running": instance.thread is not None and instance.thread.is_alive()
            }
            agents_info.append(info)
        
        # Métricas globales
        total_cycles = sum(a.cycle_count for a in self.agents.values())
        total_errors = sum(a.error_count for a in self.agents.values())
        active_agents = sum(1 for a in self.agents.values() 
                          if a.thread and a.thread.is_alive())
        
        return {
            "orchestrator_status": self.status.value,
            "timestamp": time.time(),
            "total_agents": len(self.agents),
            "active_agents": active_agents,
            "total_cycles": total_cycles,
            "total_errors": total_errors,
            "agents": agents_info
        }
    
    def get_agent_details(self, agent_id: str) -> Optional[Dict[str, Any]]:
        """Obtener detalles de un agente específico."""
        if agent_id not in self.agents:
            return None
        
        instance = self.agents[agent_id]
        dashboard = self.get_dashboard()
        
        # Encontrar el agente en el dashboard
        for agent_info in dashboard["agents"]:
            if agent_info["agent_id"] == agent_id:
                return agent_info
        
        return None
    
    def run_all_agents_once(self) -> Dict[str, Any]:
        """Ejecutar un ciclo de todos los agentes una vez."""
        results = {}
        
        for agent_id, instance in self.agents.items():
            try:
                result = instance.agent.run_cycle()
                results[agent_id] = result
                
                if result.get("success"):
                    instance.cycle_count += 1
                else:
                    instance.error_count += 1
                    
            except Exception as e:
                results[agent_id] = {"success": False, "error": str(e)}
                instance.error_count += 1
        
        gc.collect()
        return results
    
    # ========== Persistencia ==========
    
    def _persist_agent_registration(
        self,
        agent_id: str,
        cycle_interval: Optional[float]
    ) -> None:
        """Persistir registro de agente."""
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            
            config = {"cycle_interval": cycle_interval} if cycle_interval else {}
            
            cursor.execute(
                """INSERT OR REPLACE INTO orchestrator_agents
                   (agent_id, started_at, status, config)
                   VALUES (?, ?, ?, ?)""",
                (agent_id, time.time(), "registered", str(config))
            )
            conn.commit()
            conn.close()
            
        except Exception as e:
            logging.error(f"Error persistiendo registro: {e}")
    
    def _persist_agent_cycle(self, agent_id: str, result: Dict[str, Any]) -> None:
        """Persistir resultado de ciclo de agente."""
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            
            cursor.execute(
                """UPDATE orchestrator_agents
                   SET cycle_count = cycle_count + 1,
                       error_count = error_count + ?
                   WHERE agent_id = ?""",
                (0 if result.get("success") else 1, agent_id)
            )
            conn.commit()
            conn.close()
            
        except Exception as e:
            logging.error(f"Error persistiendo ciclo: {e}")
    
    def _persist_event(self, event: Dict[str, Any]) -> None:
        """Persistir evento en base de datos."""
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            
            import json
            cursor.execute(
                """INSERT INTO agent_events
                   (timestamp, event_type, source_agent, target_agent, payload)
                   VALUES (?, ?, ?, ?, ?)""",
                (event["timestamp"],
                 event["type"],
                 event["source"],
                 event.get("target"),
                 json.dumps(event.get("payload", {})))
            )
            conn.commit()
            conn.close()
            
        except Exception as e:
            logging.error(f"Error persistiendo evento: {e}")
    
    def get_events(
        self,
        event_type: Optional[str] = None,
        since_seconds: int = 3600,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """Obtener eventos históricos."""
        try:
            cutoff = time.time() - since_seconds
            
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            
            if event_type:
                cursor.execute(
                    """SELECT timestamp, event_type, source_agent, target_agent, payload
                       FROM agent_events
                       WHERE timestamp > ? AND event_type = ?
                       ORDER BY timestamp DESC
                       LIMIT ?""",
                    (cutoff, event_type, limit)
                )
            else:
                cursor.execute(
                    """SELECT timestamp, event_type, source_agent, target_agent, payload
                       FROM agent_events
                       WHERE timestamp > ?
                       ORDER BY timestamp DESC
                       LIMIT ?""",
                    (cutoff, limit)
                )
            
            rows = cursor.fetchall()
            conn.close()
            
            import json
            return [
                {
                    "timestamp": row[0],
                    "type": row[1],
                    "source": row[2],
                    "target": row[3],
                    "payload": json.loads(row[4]) if row[4] else {}
                }
                for row in rows
            ]
            
        except Exception as e:
            logging.error(f"Error obteniendo eventos: {e}")
            return []


def create_agent_orchestrator(db_path: Optional[Path] = None) -> AgentOrchestrator:
    """Factory function para crear AgentOrchestrator."""
    return AgentOrchestrator(db_path)


def register_default_agents(orchestrator: AgentOrchestrator, auto_start: bool = False) -> Dict[str, bool]:
    """
    Registrar todos los agentes por defecto en el orquestador.
    
    Task S5-S5-02: Registrar NetworkAgent y otros agentes en AgentOrchestrator
    
    Args:
        orchestrator: Instancia del orquestador
        auto_start: Iniciar agentes automáticamente después de registrar
        
    Returns:
        Dict con resultados de registro por agente
    """
    from IMV.core.agents.security_agent import create_security_agent
    from IMV.core.agents.optimization_agent import create_optimization_agent
    from IMV.core.agents.network_agent import create_network_agent
    from IMV.core.agents.seat_health_agent import create_seat_health_agent
    
    results = {}
    
    # Security Agent
    try:
        security = create_security_agent()
        results["security_agent"] = orchestrator.register_agent(security, auto_start=auto_start)
    except Exception as e:
        results["security_agent"] = False
        logging.error(f"Error registrando security_agent: {e}")
    
    # Optimization Agent
    try:
        optimization = create_optimization_agent()
        results["optimization_agent"] = orchestrator.register_agent(optimization, auto_start=auto_start)
    except Exception as e:
        results["optimization_agent"] = False
        logging.error(f"Error registrando optimization_agent: {e}")
    
    # Network Agent
    try:
        network = create_network_agent()
        results["network_agent"] = orchestrator.register_agent(network, auto_start=auto_start)
    except Exception as e:
        results["network_agent"] = False
        logging.error(f"Error registrando network_agent: {e}")
    
    # Seat Health Agent
    try:
        seat_health = create_seat_health_agent()
        results["seat_health_agent"] = orchestrator.register_agent(seat_health, auto_start=auto_start)
    except Exception as e:
        results["seat_health_agent"] = False
        logging.error(f"Error registrando seat_health_agent: {e}")
    
    gc.collect()
    return results


# Validación
if __name__ == "__main__":
    print("🎛️ Agent Orchestrator - SUITE SOBERANA")
    print("=" * 50)
    
    orchestrator = create_agent_orchestrator()
    
    print("\nDashboard:")
    dashboard = orchestrator.get_dashboard()
    print(f"  Estado: {dashboard['orchestrator_status']}")
    print(f"  Agentes: {dashboard['total_agents']}")
    print(f"  Ciclos totales: {dashboard['total_cycles']}")
    
    print("\n✅ Agent Orchestrator listo")
    print("\nUso:")
    print("  from IMV.core.agents.agent_orchestrator import create_agent_orchestrator")
    print("  orchestrator = create_agent_orchestrator()")
    print("  orchestrator.register_agent(agent, auto_start=True)")
