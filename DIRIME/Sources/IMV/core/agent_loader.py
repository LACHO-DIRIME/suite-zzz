# agent_loader.py — LOW_RAM compatible
# AGENT_LOADER — Carga y gestión de agentes .green/.blue
# Session 2 Sprint 4 Implementation

from __future__ import annotations
from pathlib import Path
import json
import re
import time
import hashlib
import gc
from enum import Enum
from typing import Optional, Dict, Any, List
from dataclasses import dataclass
import threading


# ── Estados de Agentes ───────────────────────────────────────────────────
class AgentStatus(Enum):
    """Estados de agentes."""
    INACTIVE = "inactive"
    ACTIVE = "active"
    LOADING = "loading"
    ERROR = "error"
    BUSY = "busy"


class AgentType(Enum):
    """Tipos de agentes."""
    GREEN = "green"
    BLUE = "blue"


# ── Data Classes ───────────────────────────────────────────────────────
@dataclass
class AgentDefinition:
    """Definición de agente parseada."""
    agent_id: str
    agent_type: AgentType
    genesis: str
    version: str
    tipo: str
    padre: str
    operations: Dict[str, str]
    metadata: Dict[str, Any]
    file_path: str
    loaded_at: float
    
    def __post_init__(self):
        if self.operations is None:
            self.operations = {}
        if self.metadata is None:
            self.metadata = {}


@dataclass
class AgentSession:
    """Sesión de agente con LAST_DINNER."""
    agent_id: str
    session_id: str
    user_alias: str
    created_at: float
    status: str
    context: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.context is None:
            self.context = {}


# ── Agent Loader Principal ───────────────────────────────────────────────
class AgentLoader:
    """
    Loader de agentes .green/.blue - LOW_RAM compatible.
    Parsea, carga y gestiona agentes para integración con LAST_DINNER.
    """
    
    def __init__(self):
        self.agents_dir = Path("RUNTIME/AGENTS")
        self.loaded_agents: Dict[str, AgentDefinition] = {}
        self.active_sessions: Dict[str, AgentSession] = {}
        self.max_loaded_agents = 20  # LOW_RAM limit
        self.max_active_sessions = 50  # LOW_RAM limit
        self._lock = threading.Lock()
        
    def discover_agents(self) -> List[str]:
        """Descubrir archivos de agentes .green/.blue."""
        agents = []
        
        # Buscar agentes .green
        green_files = list(self.agents_dir.glob("*.green"))
        agents.extend([str(f) for f in green_files])
        
        # Buscar agentes .blue
        blue_files = list(self.agents_dir.glob("*.blue"))
        agents.extend([str(f) for f in blue_files])
        
        return sorted(agents)
    
    def parse_agent_file(self, file_path: str) -> Optional[AgentDefinition]:
        """Parsear archivo de agente."""
        try:
            path = Path(file_path)
            if not path.exists():
                return None
            
            # Determinar tipo de agente
            if path.suffix == ".green":
                agent_type = AgentType.GREEN
            elif path.suffix == ".blue":
                agent_type = AgentType.BLUE
            else:
                return None
            
            # Leer contenido
            with open(path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Extraer metadatos principales
            agent_id = path.stem
            
            # Parsear cabecera soberana
            genesis = self._extract_field(content, "genesis")
            version = self._extract_field(content, "version")
            tipo = self._extract_field(content, "tipo")
            padre = self._extract_field(content, "padre")
            
            # Parsear operaciones
            operations = self._extract_operations(content)
            
            # Parsear metadata adicional
            metadata = self._extract_metadata(content)
            
            return AgentDefinition(
                agent_id=agent_id,
                agent_type=agent_type,
                genesis=genesis or "UNKNOWN",
                version=version or "1.0",
                tipo=tipo or "AGENTE",
                padre=padre or "UNKNOWN",
                operations=operations,
                metadata=metadata,
                file_path=file_path,
                loaded_at=time.time()
            )
            
        except Exception:
            return None
    
    def _extract_field(self, content: str, field: str) -> Optional[str]:
        """Extraer campo del contenido."""
        # Patrones comunes
        patterns = [
            rf"\[{field}\]\s*::\s*([^\n]+)",
            rf"\[{field}\]\s*:\s*([^\n]+)",
            rf"{field}\s*::\s*([^\n]+)",
            rf"{field}\s*:\s*([^\n]+)"
        ]
        
        for pattern in patterns:
            match = re.search(pattern, content, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        return None
    
    def _extract_operations(self, content: str) -> Dict[str, str]:
        """Extraer operaciones del agente."""
        operations = {}
        
        # Buscar bloques de operaciones
        operation_pattern = r"(\w+)\s*\{([^}]+)\}"
        matches = re.findall(operation_pattern, content, re.DOTALL)
        
        for op_name, op_content in matches:
            # Limpiar contenido
            op_content = re.sub(r'\s+', ' ', op_content.strip())
            operations[op_name] = op_content
        
        return operations
    
    def _extract_metadata(self, content: str) -> Dict[str, Any]:
        """Extraer metadata adicional."""
        metadata = {}
        
        # Extraer term status
        term_match = re.search(r"\[term\]\s*::\s*([^\n]+)", content)
        if term_match:
            metadata["term"] = term_match.group(1).strip()
        
        # Extraer seal of secrecy
        seal_match = re.search(r"\[seal of secrecy\]\s*::\s*([^\n]+)", content)
        if seal_match:
            metadata["seal_of_secrecy"] = seal_match.group(1).strip()
        
        # Extraer term_nuevo
        term_nuevo_match = re.search(r"\[term_nuevo\]\s*::\s*([^\n]+)", content)
        if term_nuevo_match:
            metadata["term_nuevo"] = term_nuevo_match.group(1).strip()
        
        return metadata
    
    def load_agent(self, agent_id: str) -> Dict[str, Any]:
        """Cargar agente específico."""
        try:
            with self._lock:
                # Verificar límite LOW_RAM
                if len(self.loaded_agents) >= self.max_loaded_agents:
                    self._unload_oldest_agent()
                
                # Buscar archivo del agente
                agent_file = None
                for ext in [".green", ".blue"]:
                    candidate = self.agents_dir / f"{agent_id}{ext}"
                    if candidate.exists():
                        agent_file = str(candidate)
                        break
                
                if not agent_file:
                    return {
                        'status': 'not_found',
                        'agent_id': agent_id,
                        'error': f'Agent file not found for {agent_id}'
                    }
                
                # Parsear agente
                agent_def = self.parse_agent_file(agent_file)
                if not agent_def:
                    return {
                        'status': 'parse_error',
                        'agent_id': agent_id,
                        'error': f'Failed to parse agent file for {agent_id}'
                    }
                
                # Guardar agente cargado
                self.loaded_agents[agent_id] = agent_def
                gc.collect()
                
                return {
                    'status': 'loaded',
                    'agent_id': agent_id,
                    'agent': agent_def,
                    'error': None
                }
                
        except Exception as e:
            return {
                'status': 'error',
                'agent_id': agent_id,
                'error': str(e)[:100]
            }
    
    def unload_agent(self, agent_id: str) -> bool:
        """Descargar agente."""
        try:
            with self._lock:
                if agent_id in self.loaded_agents:
                    del self.loaded_agents[agent_id]
                    
                    # Limpiar sesiones asociadas
                    sessions_to_remove = [
                        session_id for session_id, session in self.active_sessions.items()
                        if session.agent_id == agent_id
                    ]
                    for session_id in sessions_to_remove:
                        del self.active_sessions[session_id]
                    
                    gc.collect()
                    return True
        except Exception:
            pass
        return False
    
    def list_agents(self) -> Dict[str, List[str]]:
        """Listar todos los agentes disponibles."""
        try:
            agents = self.discover_agents()
            
            # Separar por tipo y extraer solo nombres
            green_agents = []
            blue_agents = []
            
            for agent_path in agents:
                path = Path(agent_path)
                agent_name = path.stem  # Solo el nombre sin extensión ni ruta
                
                if path.suffix == ".green":
                    green_agents.append(agent_name)
                elif path.suffix == ".blue":
                    blue_agents.append(agent_name)
            
            return {
                'green': green_agents,
                'blue': blue_agents
            }
        except Exception:
            return {
                'green': [],
                'blue': []
            }
    
    def _unload_oldest_agent(self) -> None:
        """Descargar agente más antiguo."""
        if not self.loaded_agents:
            return
        
        oldest_agent = min(
            self.loaded_agents.items(),
            key=lambda x: x[1].loaded_at
        )
        self.unload_agent(oldest_agent[0])
    
    def get_agent(self, agent_id: str) -> Optional[AgentDefinition]:
        """Obtener agente cargado."""
        return self.loaded_agents.get(agent_id)
    
    def list_loaded_agents(self, agent_type: Optional[AgentType] = None) -> List[str]:
        """Listar agentes cargados."""
        agents = list(self.loaded_agents.keys())
        
        if agent_type:
            agents = [
                agent_id for agent_id in agents
                if self.loaded_agents[agent_id].agent_type == agent_type
            ]
        
        return sorted(agents)
    
    def create_session(self, agent_id: str, user_alias: str = "anonymous") -> Optional[str]:
        """Crear sesión de agente con LAST_DINNER."""
        try:
            with self._lock:
                # Verificar que el agente esté cargado
                if agent_id not in self.loaded_agents:
                    return None
                
                # Verificar límite de sesiones
                if len(self.active_sessions) >= self.max_active_sessions:
                    self._cleanup_old_sessions()
                
                # Generar ID de sesión
                session_id = hashlib.sha256(
                    f"{agent_id}_{user_alias}_{time.time()}".encode()
                ).hexdigest()[:16]
                
                # Crear sesión
                session = AgentSession(
                    agent_id=agent_id,
                    session_id=session_id,
                    user_alias=user_alias,
                    created_at=time.time(),
                    status="active"
                )
                
                self.active_sessions[session_id] = session
                gc.collect()
                return session_id
                
        except Exception:
            pass
        return None
    
    def get_session(self, session_id: str) -> Optional[AgentSession]:
        """Obtener sesión activa."""
        return self.active_sessions.get(session_id)
    
    def close_session(self, session_id: str) -> bool:
        """Cerrar sesión de agente."""
        try:
            with self._lock:
                if session_id in self.active_sessions:
                    session = self.active_sessions[session_id]
                    session.status = "closed"
                    del self.active_sessions[session_id]
                    gc.collect()
                    return True
        except Exception:
            pass
        return False
    
    def _cleanup_old_sessions(self) -> None:
        """Limpiar sesiones antiguas."""
        if not self.active_sessions:
            return
        
        # Eliminar sesiones más antiguas (más de 1 hora)
        current_time = time.time()
        old_sessions = [
            session_id for session_id, session in self.active_sessions.items()
            if current_time - session.created_at > 3600  # 1 hora
        ]
        
        for session_id in old_sessions:
            self.close_session(session_id)
    
    def get_agent_status(self, agent_id: str) -> Dict[str, Any]:
        """Obtener estado completo de un agente."""
        agent = self.loaded_agents.get(agent_id)
        if not agent:
            return {"status": "not_loaded"}
        
        # Contar sesiones activas
        active_sessions = len([
            s for s in self.active_sessions.values()
            if s.agent_id == agent_id and s.status == "active"
        ])
        
        return {
            "status": "loaded",
            "agent_type": agent.agent_type.value,
            "genesis": agent.genesis,
            "version": agent.version,
            "tipo": agent.tipo,
            "padre": agent.padre,
            "operations_count": len(agent.operations),
            "active_sessions": active_sessions,
            "loaded_at": agent.loaded_at,
            "file_path": agent.file_path
        }
    
    def get_loader_status(self) -> Dict[str, Any]:
        """Obtener estado completo del loader."""
        green_agents = len([
            a for a in self.loaded_agents.values()
            if a.agent_type == AgentType.GREEN
        ])
        blue_agents = len([
            a for a in self.loaded_agents.values()
            if a.agent_type == AgentType.BLUE
        ])
        
        return {
            "loaded_agents": len(self.loaded_agents),
            "max_loaded": self.max_loaded_agents,
            "green_agents": green_agents,
            "blue_agents": blue_agents,
            "active_sessions": len(self.active_sessions),
            "max_sessions": self.max_active_sessions,
            "agents_directory": str(self.agents_dir)
        }


# ── Integración con LAST_DINNER ───────────────────────────────────────────
class AgentLastDinnerIntegration:
    """
    Integración de agentes con LAST_DINNER protocol.
    """
    
    def __init__(self, agent_loader: AgentLoader):
        self.agent_loader = agent_loader
        
    def execute_agent_operation(self, session_id: str, operation: str, 
                               params: Dict[str, Any] = None) -> Dict[str, Any]:
        """Ejecutar operación de agente en sesión LAST_DINNER."""
        try:
            session = self.agent_loader.get_session(session_id)
            if not session or session.status != "active":
                return {"error": "session_not_active"}
            
            agent = self.agent_loader.get_agent(session.agent_id)
            if not agent:
                return {"error": "agent_not_loaded"}
            
            # Verificar que la operación exista
            if operation not in agent.operations:
                return {"error": "operation_not_found"}
            
            # Simular ejecución (implementación real dependería de LAST_DINNER)
            result = {
                "session_id": session_id,
                "agent_id": session.agent_id,
                "operation": operation,
                "params": params or {},
                "result": f"executed_{operation}",
                "timestamp": time.time(),
                "status": "success"
            }
            
            # Actualizar contexto de sesión
            session.context["last_operation"] = operation
            session.context["last_execution"] = time.time()
            
            return result
            
        except Exception as e:
            return {
                "error": "execution_failed",
                "details": str(e)[:100]
            }
    
    def get_agent_operations(self, agent_id: str) -> List[str]:
        """Obtener operaciones disponibles de un agente."""
        agent = self.agent_loader.get_agent(agent_id)
        if not agent:
            return []
        
        return list(agent.operations.keys())
    
    def create_session(self, agent_id: str, session_id: str) -> Dict[str, Any]:
        """Crear sesión para agente."""
        try:
            session = AgentSession(
                session_id=session_id,
                agent_id=agent_id,
                user_alias="system",  # Valor por defecto
                status="active",
                created_at=time.time(),
                context={}
            )
            
            self.agent_loader.active_sessions[session_id] = session
            return {
                "status": "created",
                "session_id": session_id,
                "agent_id": agent_id,
                "error": None
            }
        except Exception as e:
            return {
                "status": "error",
                "session_id": session_id,
                "agent_id": agent_id,
                "error": str(e)[:100]
            }
    
    def execute_operation(self, session_id: str, operation_data: Dict[str, Any]) -> Dict[str, Any]:
        """Ejecutar operación en sesión de agente usando execute_agent_operation."""
        try:
            operation = operation_data.get('operation', '')
            params = operation_data.get('data', {})
            
            # Usar método existente en self.last_dinner
            result = self.last_dinner.execute_agent_operation(session_id, operation, params)
            
            # Convertir formato de resultado
            # execute_agent_operation retorna:
            # - Exitoso: {'status': 'success', ...}
            # - Error: {'error': 'mensaje', ...}
            
            if 'error' in result:
                return {
                    'success': False,
                    'session_id': session_id,
                    'error': result['error']
                }
            elif result.get('status') == 'success':
                return {
                    'success': True,
                    'session_id': session_id,
                    'result': result
                }
            else:
                return {
                    'success': False,
                    'session_id': session_id,
                    'error': "Unexpected result format: status=" + str(result.get('status', 'NO_STATUS'))
                }
                
        except Exception as e:
            return {
                'success': False,
                'session_id': session_id,
                'error': str(e)[:100]
            }
    
    def close_session(self, session_id: str) -> Dict[str, Any]:
        """Cerrar sesión de agente."""
        try:
            session = self.agent_loader.get_session(session_id)
            if not session:
                return {
                    "status": "session_not_found",
                    "session_id": session_id,
                    "error": f"Session {session_id} not found"
                }
            
            # Marcar sesión como cerrada
            session.status = "closed"
            session.closed_at = time.time()
            
            # Remover de sesiones activas
            if session_id in self.agent_loader.active_sessions:
                del self.agent_loader.active_sessions[session_id]
            
            return {
                "status": "closed",
                "session_id": session_id,
                "agent_id": session.agent_id,
                "error": None
            }
            
        except Exception as e:
            return {
                "status": "error",
                "session_id": session_id,
                "error": str(e)[:100]
            }
    
    def validate_agent_session(self, session_id: str) -> bool:
        """Validar que sesión de agente sea válida."""
        session = self.agent_loader.get_session(session_id)
        return session is not None and session.status == "active"


# ── Registry de Agent Loader ─────────────────────────────────────────────
class AgentLoaderRegistry:
    """
    Registry singleton para Agent Loader.
    """
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not hasattr(self, 'initialized'):
            self.loader = AgentLoader()
            self.last_dinner = AgentLastDinnerIntegration(self.loader)
            self.initialized = True
    
    @classmethod
    def get(cls) -> 'AgentLoaderRegistry':
        """Obtener instancia singleton."""
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance
    
    def get_loader(self) -> AgentLoader:
        """Obtener loader."""
        return self.loader
    
    def get_last_dinner(self) -> AgentLastDinnerIntegration:
        """Obtener integración LAST_DINNER."""
        return self.last_dinner
    
    def load_agent(self, agent_id: str) -> Dict[str, Any]:
        """Cargar un agente específico."""
        try:
            result = self.loader.load_agent(agent_id)
            return {
                'success': result.get('status') == 'loaded',
                'agent_id': agent_id,
                'agent_data': result.get('agent', {}) if isinstance(result, dict) else result.__dict__ if hasattr(result, '__dict__') else {},
                'error': None if result.get('status') == 'loaded' else result.get('error', 'Load failed')
            }
        except Exception as e:
            return {
                'success': False,
                'agent_id': agent_id,
                'error': str(e)[:100]
            }
    
    def create_session(self, agent_id: str, session_id: str) -> Dict[str, Any]:
        """Crear sesión para agente."""
        try:
            result = self.last_dinner.create_session(agent_id, session_id)
            return {
                'success': result.get('status') == 'created',
                'session_id': result.get('session_id', session_id),
                'agent_id': agent_id,
                'error': None if result.get('status') == 'created' else result.get('error', 'Session creation failed')
            }
        except Exception as e:
            return {
                'success': False,
                'session_id': session_id,
                'agent_id': agent_id,
                'error': str(e)[:100]
            }
    
    def execute_operation(self, session_id: str, operation_data: Dict[str, Any]) -> Dict[str, Any]:
        """Ejecutar operación en sesión de agente."""
        try:
            result = self.last_dinner.execute_operation(session_id, operation_data)
            return {
                'success': result.get('status') == 'executed',
                'session_id': session_id,
                'result': result.get('result', {}),
                'error': None if result.get('status') == 'executed' else result.get('error', 'Execution failed')
            }
        except Exception as e:
            return {
                'success': False,
                'session_id': session_id,
                'error': str(e)[:100]
            }
    
    def close_session(self, session_id: str) -> Dict[str, Any]:
        """Cerrar sesión de agente."""
        try:
            result = self.last_dinner.close_session(session_id)
            return {
                'success': result.get('status') == 'closed',
                'session_id': session_id,
                'error': None if result.get('status') == 'closed' else result.get('error', 'Session close failed')
            }
        except Exception as e:
            return {
                'success': False,
                'session_id': session_id,
                'error': str(e)[:100]
            }
    
    def list_agents(self) -> Dict[str, List[str]]:
        """Listar todos los agentes disponibles."""
        try:
            agents = self.loader.list_agents()
            return {
                'success': True,
                'green_agents': agents.get('green', []),
                'blue_agents': agents.get('blue', []),
                'total_count': len(agents.get('green', [])) + len(agents.get('blue', []))
            }
        except Exception as e:
            return {
                'success': False,
                'green_agents': [],
                'blue_agents': [],
                'error': str(e)[:100]
            }


# ── Funciones de Utilidad LOW_RAM ─────────────────────────────────────
def cleanup_agent_memory() -> None:
    """Forzar garbage collection para agentes."""
    gc.collect()


def get_agent_memory_usage() -> Dict[str, int]:
    """Retornar estadísticas de uso de memoria de agentes."""
    return {
        "total_objects": len(gc.get_objects()),
        "collectable_objects": len([obj for obj in gc.get_objects() if gc.is_tracked(obj)]),
        "gc_stats": gc.get_stats() if hasattr(gc, 'get_stats') else {}
    }


# ── Validación de Módulo ─────────────────────────────────────────────
if __name__ == "__main__":
    # Test básico de importación y creación
    print("agent_loader.py - LOW_RAM compatible")
    print(f"Memory usage: {get_agent_memory_usage()}")
    
    # Test registry
    registry = AgentLoaderRegistry.get()
    print(f"Registry creado: AgentLoader + LastDinner integration")
    
    # Test descubrimiento de agentes
    agents = registry.loader.discover_agents()
    print(f"Agentes descubiertos: {len(agents)}")
    
    # Test carga de un agente
    if agents:
        first_agent = Path(agents[0]).stem
        success = registry.loader.load_agent(first_agent)
        print(f"Carga agente {first_agent}: {success}")
        
        if success:
            status = registry.loader.get_agent_status(first_agent)
            print(f"Estado: {status['status']}, Tipo: {status.get('agent_type')}")
    
    print("✅ agent_loader.py importado y funcional")
