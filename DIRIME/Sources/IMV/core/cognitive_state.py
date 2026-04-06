"""
Session 5 - Cognitive State Framework
Framework de estado cognitivo para SUITE SOBERANA

Implementa gestión de estado cognitivo del sistema, integración con
NERVE_CELL_RUNNER, preservación de contexto y decisiones autónomas.
"""

import json
import time
import gc
from enum import Enum
from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, field, asdict
from pathlib import Path
import sqlite3
import hashlib


class CognitiveState(Enum):
    """Estados cognitivos del sistema."""
    INITIALIZING = "initializing"
    OBSERVING = "observing"
    PROCESSING = "processing"
    DECIDING = "deciding"
    ACTING = "acting"
    REFLECTING = "reflecting"
    RESTING = "resting"
    ALERT = "alert"
    CRITICAL = "critical"


class DecisionType(Enum):
    """Tipos de decisiones autónomas."""
    ROUTINE = "routine"
    ADAPTIVE = "adaptive"
    EMERGENCY = "emergency"
    STRATEGIC = "strategic"
    LEARNING = "learning"


@dataclass
class CognitiveContext:
    """Contexto cognitivo preservado."""
    session_id: str
    timestamp: float
    state: CognitiveState
    priority: int
    variables: Dict[str, Any] = field(default_factory=dict)
    history: List[Dict[str, Any]] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "session_id": self.session_id,
            "timestamp": self.timestamp,
            "state": self.state.value,
            "priority": self.priority,
            "variables": self.variables.copy(),
            "history": self.history[-100:],  # Limitar historial
            "metadata": self.metadata.copy()
        }


@dataclass
class AutonomousDecision:
    """Decisión autónoma del sistema."""
    decision_id: str
    timestamp: float
    decision_type: DecisionType
    context: str
    action: str
    confidence: float
    reasoning: str
    executed: bool = False
    result: Optional[Dict[str, Any]] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "decision_id": self.decision_id,
            "timestamp": self.timestamp,
            "decision_type": self.decision_type.value,
            "context": self.context,
            "action": self.action,
            "confidence": self.confidence,
            "reasoning": self.reasoning,
            "executed": self.executed,
            "result": self.result
        }


class CognitiveStateManager:
    """
    Gestor de estado cognitivo del sistema.
    
    Implementa:
    - Gestión de estados cognitivos
    - Integración con NERVE_CELL_RUNNER
    - Preservación de contexto
    - Decisiones autónomas
    - Aprendizaje adaptativo
    """
    
    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = db_path or Path("cognitive_state.db")
        self.current_state = CognitiveState.INITIALIZING
        self.contexts: Dict[str, CognitiveContext] = {}
        self.decisions: List[AutonomousDecision] = []
        self.state_handlers: Dict[CognitiveState, Callable] = {}
        self.max_decisions = 10000
        self.max_contexts = 1000
        
        # Inicializar base de datos
        self._init_database()
        
        # Registrar handlers por defecto
        self._register_default_handlers()
        
        gc.collect()
    
    def _init_database(self) -> None:
        """Inicializar SQLite para persistencia."""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        
        # Tabla de contextos
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS contexts (
                session_id TEXT PRIMARY KEY,
                timestamp REAL,
                state TEXT,
                priority INTEGER,
                data TEXT
            )
        """)
        
        # Tabla de decisiones
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS decisions (
                decision_id TEXT PRIMARY KEY,
                timestamp REAL,
                decision_type TEXT,
                context TEXT,
                action TEXT,
                confidence REAL,
                reasoning TEXT,
                executed INTEGER,
                result TEXT
            )
        """)
        
        conn.commit()
        conn.close()
        gc.collect()
    
    def _register_default_handlers(self) -> None:
        """Registrar handlers de estado por defecto."""
        self.state_handlers = {
            CognitiveState.OBSERVING: self._handle_observing,
            CognitiveState.PROCESSING: self._handle_processing,
            CognitiveState.DECIDING: self._handle_deciding,
            CognitiveState.ACTING: self._handle_acting,
            CognitiveState.REFLECTING: self._handle_reflecting,
            CognitiveState.RESTING: self._handle_resting,
            CognitiveState.ALERT: self._handle_alert,
            CognitiveState.CRITICAL: self._handle_critical
        }
    
    def transition_to(self, new_state: CognitiveState, context: Optional[str] = None) -> bool:
        """
        Transicionar a nuevo estado cognitivo.
        
        Args:
            new_state: Estado objetivo
            context: Contexto de la transición
            
        Returns:
            True si transición exitosa
        """
        try:
            old_state = self.current_state
            self.current_state = new_state
            
            # Ejecutar handler del nuevo estado
            handler = self.state_handlers.get(new_state)
            if handler:
                handler(context)
            
            # Preservar contexto
            self._persist_context(old_state, new_state, context)
            
            gc.collect()
            return True
            
        except Exception as e:
            self.current_state = CognitiveState.ALERT
            self._register_decision(
                DecisionType.EMERGENCY,
                f"Error en transición de estado: {e}",
                "activate_recovery_protocol",
                0.5,
                "Fallback por error"
            )
            return False
    
    def _handle_observing(self, context: Optional[str] = None) -> None:
        """Handler para estado OBSERVING."""
        pass  # Recolectar datos del entorno
    
    def _handle_processing(self, context: Optional[str] = None) -> None:
        """Handler para estado PROCESSING."""
        pass  # Procesar información recopilada
    
    def _handle_deciding(self, context: Optional[str] = None) -> None:
        """Handler para estado DECIDING."""
        pass  # Evaluar opciones y decidir
    
    def _handle_acting(self, context: Optional[str] = None) -> None:
        """Handler para estado ACTING."""
        pass  # Ejecutar acciones decididas
    
    def _handle_reflecting(self, context: Optional[str] = None) -> None:
        """Handler para estado REFLECTING."""
        pass  # Analizar resultados y aprender
    
    def _handle_resting(self, context: Optional[str] = None) -> None:
        """Handler para estado RESTING."""
        gc.collect()  # Liberar memoria en reposo
    
    def _handle_alert(self, context: Optional[str] = None) -> None:
        """Handler para estado ALERT."""
        pass  # Aumentar vigilancia
    
    def _handle_critical(self, context: Optional[str] = None) -> None:
        """Handler para estado CRITICAL."""
        pass  # Activar protocolos de emergencia
    
    def _persist_context(self, old_state: CognitiveState, new_state: CognitiveState, context: Optional[str]) -> None:
        """Persistir contexto de transición."""
        session_id = f"ctx_{int(time.time() * 1000)}"
        
        cognitive_ctx = CognitiveContext(
            session_id=session_id,
            timestamp=time.time(),
            state=new_state,
            priority=5,
            variables={"previous_state": old_state.value, "transition_context": context},
            history=[{"from": old_state.value, "to": new_state.value, "at": time.time()}]
        )
        
        self.contexts[session_id] = cognitive_ctx
        
        # Limitar contextos en memoria
        if len(self.contexts) > self.max_contexts:
            oldest = min(self.contexts.items(), key=lambda x: x[1].timestamp)
            del self.contexts[oldest[0]]
        
        # Persistir en SQLite
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        cursor.execute(
            "INSERT OR REPLACE INTO contexts (session_id, timestamp, state, priority, data) VALUES (?, ?, ?, ?, ?)",
            (session_id, cognitive_ctx.timestamp, new_state.value, 5, json.dumps(cognitive_ctx.to_dict()))
        )
        conn.commit()
        conn.close()
        gc.collect()
    
    def _register_decision(self, decision_type: DecisionType, context: str, action: str, confidence: float, reasoning: str) -> str:
        """Registrar decisión autónoma."""
        decision_id = f"dec_{int(time.time() * 1000)}_{hashlib.md5(action.encode()).hexdigest()[:8]}"
        
        decision = AutonomousDecision(
            decision_id=decision_id,
            timestamp=time.time(),
            decision_type=decision_type,
            context=context,
            action=action,
            confidence=confidence,
            reasoning=reasoning
        )
        
        self.decisions.append(decision)
        
        # Limitar decisiones en memoria
        if len(self.decisions) > self.max_decisions:
            self.decisions = self.decisions[-self.max_decisions:]
        
        # Persistir en SQLite
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        cursor.execute(
            """INSERT OR REPLACE INTO decisions 
               (decision_id, timestamp, decision_type, context, action, confidence, reasoning, executed, result) 
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (decision_id, decision.timestamp, decision_type.value, context, action, confidence, reasoning, 0, None)
        )
        conn.commit()
        conn.close()
        gc.collect()
        
        return decision_id
    
    def make_decision(self, decision_type: DecisionType, context: str, action: str, confidence: float, reasoning: str) -> str:
        """
        Tomar decisión autónoma.
        
        Args:
            decision_type: Tipo de decisión
            context: Contexto de la decisión
            action: Acción a ejecutar
            confidence: Nivel de confianza (0.0-1.0)
            reasoning: Razonamiento detrás de la decisión
            
        Returns:
            ID de la decisión registrada
        """
        decision_id = self._register_decision(decision_type, context, action, confidence, reasoning)
        
        # Transicionar a estado DECIDING
        if self.current_state != CognitiveState.DECIDING:
            self.transition_to(CognitiveState.DECIDING, f"Decision {decision_id}")
        
        return decision_id
    
    def execute_decision(self, decision_id: str, result: Dict[str, Any]) -> bool:
        """
        Marcar decisión como ejecutada con resultado.
        
        Args:
            decision_id: ID de la decisión
            result: Resultado de la ejecución
            
        Returns:
            True si actualización exitosa
        """
        for decision in self.decisions:
            if decision.decision_id == decision_id:
                decision.executed = True
                decision.result = result
                
                # Actualizar en SQLite
                conn = sqlite3.connect(str(self.db_path))
                cursor = conn.cursor()
                cursor.execute(
                    "UPDATE decisions SET executed = 1, result = ? WHERE decision_id = ?",
                    (json.dumps(result), decision_id)
                )
                conn.commit()
                conn.close()
                gc.collect()
                return True
        
        return False
    
    def get_state_report(self) -> Dict[str, Any]:
        """Generar reporte completo del estado cognitivo."""
        return {
            "current_state": self.current_state.value,
            "contexts_in_memory": len(self.contexts),
            "decisions_in_memory": len(self.decisions),
            "decisions_executed": sum(1 for d in self.decisions if d.executed),
            "database_path": str(self.db_path),
            "memory_optimized": True
        }
    
    def integrate_with_nerve_cell(self, nerve_cell_data: Dict[str, Any]) -> bool:
        """
        Integrar datos de NERVE_CELL_RUNNER.
        
        Args:
            nerve_cell_data: Datos del nerve cell runner
            
        Returns:
            True si integración exitosa
        """
        try:
            # Extraer información relevante
            cell_state = nerve_cell_data.get("state", "unknown")
            cell_priority = nerve_cell_data.get("priority", 0)
            
            # Ajustar estado cognitivo según nerve cell
            if cell_priority > 80:
                self.transition_to(CognitiveState.ALERT, "High priority nerve cell signal")
            elif cell_state == "resting":
                self.transition_to(CognitiveState.RESTING, "Nerve cell resting")
            else:
                self.transition_to(CognitiveState.PROCESSING, "Processing nerve cell data")
            
            gc.collect()
            return True
            
        except Exception as e:
            self._register_decision(
                DecisionType.EMERGENCY,
                f"Integration error: {e}",
                "log_error_continue",
                0.3,
                "Continue despite error"
            )
            return False
    
    def cleanup(self) -> None:
        """Limpiar recursos (LOW_RAM)."""
        self.contexts.clear()
        self.decisions.clear()
        gc.collect()
    
    def make_llm_decision(
        self,
        context: str,
        available_actions: List[str],
        llm_service: Optional[Any] = None
    ) -> Dict[str, Any]:
        """
        Tomar decisión asistida por LLM.
        
        Args:
            context: Descripción del contexto de decisión
            available_actions: Lista de acciones posibles
            llm_service: Instancia de LLMService (opcional)
            
        Returns:
            Decisión con reasoning LLM-augmented
        """
        try:
            # Si no hay LLM service, fallback a decisión programática
            if llm_service is None:
                # Import lazy para evitar circular dependency
                from IMV.core.llm_service import get_llm_service
                llm_service = get_llm_service()
            
            # Construir prompt para LLM
            prompt = f"""Eres un agente de decisión en SUITE SOBERANA.

Contexto: {context}

Acciones disponibles:
{chr(10).join(f"- {i+1}. {action}" for i, action in enumerate(available_actions))}

Analiza la situación y selecciona la mejor acción.
Responde EXACTAMENTE en este formato JSON:
{{
  "selected_action": "nombre_de_accion",
  "confidence": 0.0-1.0,
  "reasoning": "explicación breve"
}}

Solo responde con el JSON, sin texto adicional."""
            
            # Llamar a LLM
            response = llm_service.generate(prompt, use_cache=True)
            
            if response.success:
                # Parsear respuesta JSON
                import json
                content = response.content.strip()
                
                # Extraer JSON de markdown si es necesario
                if "```json" in content:
                    content = content.split("```json")[1].split("```")[0].strip()
                elif "```" in content:
                    content = content.split("```")[1].split("```")[0].strip()
                
                try:
                    llm_decision = json.loads(content)
                    
                    # Validar campos requeridos
                    selected_action = llm_decision.get("selected_action", available_actions[0])
                    confidence = llm_decision.get("confidence", 0.5)
                    reasoning = llm_decision.get("reasoning", "No reasoning provided")
                    
                    # Verificar que la acción es válida
                    if selected_action not in available_actions:
                        selected_action = available_actions[0]
                        confidence = 0.3
                        reasoning = f"LLM selected invalid action. Fallback to {selected_action}"
                    
                    # Registrar decisión
                    decision_id = self.make_decision(
                        DecisionType.ADAPTIVE,
                        context,
                        selected_action,
                        confidence,
                        f"[LLM-{response.model_used}] {reasoning}"
                    )
                    
                    return {
                        "decision_id": decision_id,
                        "action": selected_action,
                        "confidence": confidence,
                        "reasoning": reasoning,
                        "llm_provider": response.provider.value,
                        "llm_model": response.model_used,
                        "llm_latency_ms": response.latency_ms,
                        "success": True
                    }
                    
                except json.JSONDecodeError:
                    # Fallback si el JSON es inválido
                    decision_id = self.make_decision(
                        DecisionType.ROUTINE,
                        context,
                        available_actions[0],
                        0.5,
                        "LLM response parsing failed, using default"
                    )
                    
                    return {
                        "decision_id": decision_id,
                        "action": available_actions[0],
                        "confidence": 0.5,
                        "reasoning": "JSON parse error from LLM",
                        "llm_provider": response.provider.value if response.success else "none",
                        "success": False,
                        "error": "json_parse_error"
                    }
            else:
                # LLM falló, usar decisión programática
                decision_id = self.make_decision(
                    DecisionType.ROUTINE,
                    context,
                    available_actions[0],
                    0.5,
                    f"LLM unavailable ({response.error}), using heuristic"
                )
                
                return {
                    "decision_id": decision_id,
                    "action": available_actions[0],
                    "confidence": 0.5,
                    "reasoning": "LLM service unavailable",
                    "llm_provider": "none",
                    "success": False,
                    "error": response.error
                }
                
        except Exception as e:
            # Error general, usar fallback
            decision_id = self.make_decision(
                DecisionType.EMERGENCY,
                context,
                available_actions[0] if available_actions else "fallback",
                0.3,
                f"Error in LLM decision: {e}"
            )
            
            return {
                "decision_id": decision_id,
                "action": available_actions[0] if available_actions else "fallback",
                "confidence": 0.3,
                "reasoning": f"Exception: {e}",
                "success": False,
                "error": str(e)
            }


# Singleton instance
_cognitive_manager = None


def get_cognitive_manager() -> CognitiveStateManager:
    """Obtener instancia singleton del gestor cognitivo."""
    global _cognitive_manager
    if _cognitive_manager is None:
        _cognitive_manager = CognitiveStateManager()
    return _cognitive_manager


# Validation
if __name__ == "__main__":
    print("cognitive_state.py - LOW_RAM compatible")
    
    # Test básico
    manager = get_cognitive_manager()
    print(f"Initial state: {manager.current_state.value}")
    
    # Test transición
    manager.transition_to(CognitiveState.OBSERVING, "Test")
    print(f"After transition: {manager.current_state.value}")
    
    # Test decisión
    dec_id = manager.make_decision(
        DecisionType.ROUTINE,
        "Test context",
        "test_action",
        0.8,
        "Test reasoning"
    )
    print(f"Decision created: {dec_id}")
    
    print("✅ cognitive_state.py funcional")
