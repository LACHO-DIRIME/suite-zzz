"""
Session 5 - S3: LLM Agents
Agentes autónomos con reasoning LLM para SUITE SOBERANA

Implementa arquitectura perceive-reason-act-learn para agentes
inteligentes que operan sobre CryptoSeats y SocialComponents.
"""

import time
import gc
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, field
from enum import Enum

from IMV.core.cognitive_state import CognitiveStateManager, CognitiveState, DecisionType
from IMV.core.llm_service import LLMService, LLMResponse


class AgentStatus(Enum):
    """Estados de un agente autónomo."""
    IDLE = "idle"
    OBSERVING = "observing"
    REASONING = "reasoning"
    ACTING = "acting"
    LEARNING = "learning"
    ERROR = "error"
    PAUSED = "paused"


@dataclass
class AgentObservation:
    """Observación del entorno por un agente."""
    timestamp: float
    sensor_data: Dict[str, Any]
    context: str
    priority: int = 5  # 1-10, 10 = crítico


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


class LLMAgent(ABC):
    """
    Agente base con reasoning LLM.
    
    Implementa ciclo perceive-reason-act-learn:
    1. perceive() - Observar estado del sistema
    2. reason() - LLM analiza y decide
    3. act() - Ejecutar acciones
    4. learn() - Actualizar con resultados
    """
    
    def __init__(
        self,
        agent_id: str,
        llm_service: Optional[LLMService] = None,
        cognitive_manager: Optional[CognitiveStateManager] = None
    ):
        self.agent_id = agent_id
        self.status = AgentStatus.IDLE
        self.llm_service = llm_service
        self.cognitive = cognitive_manager or CognitiveStateManager()
        
        # Historial
        self.observations: List[AgentObservation] = []
        self.actions: List[AgentAction] = []
        self.max_history = 100
        
        # Métricas
        self.total_decisions = 0
        self.successful_actions = 0
        self.failed_actions = 0
        
        # Callbacks
        self.on_action_executed: Optional[Callable[[AgentAction], None]] = None
        self.on_error: Optional[Callable[[str], None]] = None
    
    @abstractmethod
    def perceive(self) -> AgentObservation:
        """
        Observar el entorno y recolectar datos.
        
        Returns:
            AgentObservation con datos sensoriales
        """
        pass
    
    def reason(self, observation: AgentObservation) -> AgentAction:
        """
        Razonar sobre la observación usando LLM.
        
        Args:
            observation: Datos del entorno
            
        Returns:
            AgentAction decidida
        """
        self.status = AgentStatus.REASONING
        
        # Construir contexto para LLM
        context = self._build_context(observation)
        available_actions = self._get_available_actions()
        
        # Usar cognitive manager para decisión LLM
        result = self.cognitive.make_llm_decision(
            context=context,
            available_actions=[a["name"] for a in available_actions],
            llm_service=self.llm_service
        )
        
        # Encontrar acción completa
        action_def = next(
            (a for a in available_actions if a["name"] == result["action"]),
            available_actions[0] if available_actions else {"name": "noop", "params": {}}
        )
        
        action = AgentAction(
            action_type=action_def.get("type", "generic"),
            target=action_def.get("target", "system"),
            parameters=action_def.get("params", {}),
            timestamp=time.time(),
            llm_reasoning=result.get("reasoning", ""),
            confidence=result.get("confidence", 0.5)
        )
        
        self.total_decisions += 1
        gc.collect()
        
        return action
    
    @abstractmethod
    def act(self, action: AgentAction) -> Dict[str, Any]:
        """
        Ejecutar acción en el sistema.
        
        Args:
            action: Acción a ejecutar
            
        Returns:
            Resultado de la acción
        """
        pass
    
    def learn(self, action: AgentAction, result: Dict[str, Any]) -> None:
        """
        Aprender del resultado de la acción.
        
        Args:
            action: Acción ejecutada
            result: Resultado obtenido
        """
        self.status = AgentStatus.LEARNING
        
        action.result = result
        action.executed = True
        
        # Actualizar métricas
        if result.get("success", False):
            self.successful_actions += 1
        else:
            self.failed_actions += 1
        
        # Guardar en historial
        self.actions.append(action)
        if len(self.actions) > self.max_history:
            self.actions = self.actions[-self.max_history:]
        
        # Callback
        if self.on_action_executed:
            self.on_action_executed(action)
        
        gc.collect()
    
    def run_cycle(self) -> Optional[AgentAction]:
        """
        Ejecutar un ciclo completo perceive-reason-act-learn.
        
        Returns:
            AgentAction ejecutada o None si error
        """
        try:
            # 1. Perceive
            self.status = AgentStatus.OBSERVING
            observation = self.perceive()
            self.observations.append(observation)
            
            # Limitar historial
            if len(self.observations) > self.max_history:
                self.observations = self.observations[-self.max_history:]
            
            # 2. Reason
            action = self.reason(observation)
            
            # 3. Act
            self.status = AgentStatus.ACTING
            result = self.act(action)
            
            # 4. Learn
            self.learn(action, result)
            
            self.status = AgentStatus.IDLE
            return action
            
        except Exception as e:
            self.status = AgentStatus.ERROR
            if self.on_error:
                self.on_error(str(e))
            return None
    
    def _build_context(self, observation: AgentObservation) -> str:
        """Construir contexto para LLM."""
        base = f"""Eres el agente {self.agent_id} en SUITE SOBERANA.

Estado actual: {self.status.value}
Prioridad de observación: {observation.priority}/10

Datos del entorno:
{self._format_sensor_data(observation.sensor_data)}

Contexto adicional: {observation.context}

Historial reciente: {len(self.actions)} acciones ejecutadas
Tasa de éxito: {self._get_success_rate():.1%}
"""
        return base
    
    @abstractmethod
    def _get_available_actions(self) -> List[Dict[str, Any]]:
        """Retornar lista de acciones disponibles."""
        pass
    
    def _format_sensor_data(self, data: Dict[str, Any]) -> str:
        """Formatear datos sensoriales para prompt."""
        lines = []
        for key, value in data.items():
            if isinstance(value, dict):
                lines.append(f"  {key}:")
                for k, v in value.items():
                    lines.append(f"    - {k}: {v}")
            else:
                lines.append(f"  - {key}: {value}")
        return "\n".join(lines)
    
    def _get_success_rate(self) -> float:
        """Calcular tasa de éxito."""
        if self.total_decisions == 0:
            return 1.0
        return self.successful_actions / self.total_decisions
    
    def get_status_report(self) -> Dict[str, Any]:
        """Generar reporte de estado del agente."""
        return {
            "agent_id": self.agent_id,
            "status": self.status.value,
            "total_decisions": self.total_decisions,
            "successful_actions": self.successful_actions,
            "failed_actions": self.failed_actions,
            "success_rate": self._get_success_rate(),
            "observations_count": len(self.observations),
            "actions_count": len(self.actions),
            "llm_available": self.llm_service is not None
        }
    
    def pause(self) -> None:
        """Pausar agente."""
        self.status = AgentStatus.PAUSED
    
    def resume(self) -> None:
        """Reanudar agente."""
        self.status = AgentStatus.IDLE


# Registry de agentes
_agent_registry: Dict[str, LLMAgent] = {}


def register_agent(agent: LLMAgent) -> None:
    """Registrar agente en el sistema."""
    _agent_registry[agent.agent_id] = agent


def get_agent(agent_id: str) -> Optional[LLMAgent]:
    """Obtener agente por ID."""
    return _agent_registry.get(agent_id)


def list_agents() -> List[str]:
    """Listar todos los agentes registrados."""
    return list(_agent_registry.keys())


if __name__ == "__main__":
    print("🤖 LLM Agent Base - SUITE SOBERANA")
    print("=" * 50)
    print("\nEsta clase es abstracta. Implementa:")
    print("  - perceive()")
    print("  - act()")
    print("  - _get_available_actions()")
    print("\nPara crear agentes específicos.")
