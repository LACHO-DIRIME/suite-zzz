"""
Session 5 - S1: Tests Agent Orchestrator
Tests de integración para el coordinador multi-agente.

Sprint 5 Session 1 - Task S5-S1-29
"""

import unittest
import tempfile
import shutil
import time
import threading
from pathlib import Path
from typing import Dict, Any

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from IMV.core.agents.agent_orchestrator import AgentOrchestrator, create_agent_orchestrator, OrchestratorStatus
from IMV.core.agents.base_agent import BaseAgent, AgentStatus, AgentObservation, AgentAction


class TestAgent(BaseAgent):
    """Agente de prueba para testing del orquestador."""
    agent_id = "test_agent"
    
    def __init__(self, db_dir: Path = None, fail_after_cycles: int = None):
        super().__init__(db_dir)
        self.fail_after_cycles = fail_after_cycles
        self._cycle_count = 0
    
    def analyze(self, context: Dict[str, Any]) -> Dict[str, Any]:
        self._cycle_count += 1
        if self.fail_after_cycles and self._cycle_count > self.fail_after_cycles:
            raise ValueError("Simulated failure")
        return {"test": True, "cycle": self._cycle_count}
    
    def act(self, analysis: Dict[str, Any]) -> AgentAction:
        return AgentAction(
            action_type="test",
            target="test",
            parameters=analysis,
            timestamp=time.time()
        )


class TestAgentOrchestrator(unittest.TestCase):
    """Tests para AgentOrchestrator."""
    
    def setUp(self):
        """Configurar entorno de test."""
        self.temp_dir = tempfile.mkdtemp()
        self.db_dir = Path(self.temp_dir)
        self.orchestrator = create_agent_orchestrator(self.db_dir / "orchestrator.db")
    
    def tearDown(self):
        """Limpiar después de test."""
        # Detener todos los agentes
        for agent_id in list(self.orchestrator.agents.keys()):
            self.orchestrator.stop_agent(agent_id)
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_initialization(self):
        """Test inicialización del orquestador."""
        self.assertEqual(self.orchestrator.status, OrchestratorStatus.STOPPED)
        self.assertEqual(len(self.orchestrator.agents), 0)
        self.assertTrue(self.orchestrator.db_path.exists())
    
    def test_register_agent(self):
        """Test registro de agente."""
        agent = TestAgent(self.db_dir)
        
        result = self.orchestrator.register_agent(agent)
        
        self.assertTrue(result)
        self.assertIn("test_agent", self.orchestrator.agents)
        self.assertEqual(self.orchestrator.agents["test_agent"].agent, agent)
    
    def test_register_agent_auto_start(self):
        """Test registro con auto_start."""
        agent = TestAgent(self.db_dir)
        
        result = self.orchestrator.register_agent(agent, auto_start=True, cycle_interval=0.1)
        
        self.assertTrue(result)
        time.sleep(0.2)  # Esperar a que inicie
        
        instance = self.orchestrator.agents["test_agent"]
        self.assertIsNotNone(instance.thread)
        self.assertTrue(instance.thread.is_alive())
    
    def test_unregister_agent(self):
        """Test desregistro de agente."""
        agent = TestAgent(self.db_dir)
        self.orchestrator.register_agent(agent)
        
        result = self.orchestrator.unregister_agent("test_agent")
        
        self.assertTrue(result)
        self.assertNotIn("test_agent", self.orchestrator.agents)
    
    def test_start_stop_agent(self):
        """Test iniciar y detener agente."""
        agent = TestAgent(self.db_dir)
        self.orchestrator.register_agent(agent)
        
        # Iniciar
        start_result = self.orchestrator.start_agent("test_agent", cycle_interval=0.1)
        self.assertTrue(start_result)
        
        time.sleep(0.2)
        instance = self.orchestrator.agents["test_agent"]
        self.assertTrue(instance.thread.is_alive())
        
        # Detener
        stop_result = self.orchestrator.stop_agent("test_agent")
        self.assertTrue(stop_result)
        
        time.sleep(0.1)
        self.assertFalse(instance.thread.is_alive())
    
    def test_get_dashboard_empty(self):
        """Test dashboard vacío."""
        dashboard = self.orchestrator.get_dashboard()
        
        self.assertIn("orchestrator_status", dashboard)
        self.assertIn("total_agents", dashboard)
        self.assertIn("agents", dashboard)
        self.assertEqual(dashboard["total_agents"], 0)
    
    def test_get_dashboard_with_agents(self):
        """Test dashboard con agentes."""
        # Registrar dos agentes
        agent1 = TestAgent(self.db_dir)
        agent2 = TestAgent(self.db_dir)
        agent2.agent_id = "test_agent_2"
        
        self.orchestrator.register_agent(agent1)
        self.orchestrator.register_agent(agent2)
        
        dashboard = self.orchestrator.get_dashboard()
        
        self.assertEqual(dashboard["total_agents"], 2)
        self.assertEqual(len(dashboard["agents"]), 2)
    
    def test_run_all_agents_once(self):
        """Test ejecutar todos los agentes una vez."""
        # Registrar agentes
        agent1 = TestAgent(self.db_dir)
        agent2 = TestAgent(self.db_dir)
        agent2.agent_id = "test_agent_2"
        
        self.orchestrator.register_agent(agent1)
        self.orchestrator.register_agent(agent2)
        
        results = self.orchestrator.run_all_agents_once()
        
        self.assertIn("test_agent", results)
        self.assertIn("test_agent_2", results)
        self.assertTrue(results["test_agent"]["success"])
    
    def test_event_system(self):
        """Test sistema de eventos."""
        events_received = []
        
        def event_handler(event):
            events_received.append(event)
        
        self.orchestrator.register_event_handler("test_event", event_handler)
        
        # Emitir evento
        self.orchestrator._emit_event("test_event", "source_agent", payload={"data": "test"})
        
        time.sleep(0.1)
        self.assertEqual(len(events_received), 1)
        self.assertEqual(events_received[0]["type"], "test_event")
        self.assertEqual(events_received[0]["source"], "source_agent")
    
    def test_broadcast_message(self):
        """Test broadcast de mensajes."""
        agent1 = TestAgent(self.db_dir)
        agent2 = TestAgent(self.db_dir)
        agent2.agent_id = "agent_2"
        
        self.orchestrator.register_agent(agent1)
        self.orchestrator.register_agent(agent2)
        
        result = self.orchestrator.broadcast_message(
            "agent_1",
            "Test message",
            "info"
        )
        
        self.assertTrue(result)
        
        # Verificar que el evento fue persistido
        events = self.orchestrator.get_events(event_type="agent_message", since_seconds=1)
        self.assertGreater(len(events), 0)
    
    def test_get_events(self):
        """Test obtener eventos históricos."""
        # Emitir algunos eventos
        self.orchestrator._emit_event("type1", "source1")
        self.orchestrator._emit_event("type2", "source2")
        time.sleep(0.1)
        
        events = self.orchestrator.get_events(since_seconds=1)
        
        self.assertIsInstance(events, list)
        self.assertGreaterEqual(len(events), 2)
    
    def test_max_concurrent_agents(self):
        """Test límite de agentes concurrentes."""
        # Crear más agentes que el límite
        for i in range(self.orchestrator.max_concurrent_agents + 2):
            agent = TestAgent(self.db_dir)
            agent.agent_id = f"test_agent_{i}"
            result = self.orchestrator.register_agent(agent)
            
            if i < self.orchestrator.max_concurrent_agents:
                self.assertTrue(result)
            else:
                self.assertFalse(result)
    
    def test_agent_cycle_counting(self):
        """Test conteo de ciclos de agente."""
        agent = TestAgent(self.db_dir)
        self.orchestrator.register_agent(agent, auto_start=True, cycle_interval=0.05)
        
        time.sleep(0.3)  # Esperar varios ciclos
        
        instance = self.orchestrator.agents["test_agent"]
        self.assertGreater(instance.cycle_count, 0)
        
        # Detener
        self.orchestrator.stop_agent("test_agent")


class TestAgentOrchestratorIntegration(unittest.TestCase):
    """Tests de integración más complejos."""
    
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.db_dir = Path(self.temp_dir)
        self.orchestrator = create_agent_orchestrator(self.db_dir / "orchestrator.db")
    
    def tearDown(self):
        for agent_id in list(self.orchestrator.agents.keys()):
            self.orchestrator.stop_agent(agent_id)
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_multiple_agents_lifecycle(self):
        """Test ciclo de vida de múltiples agentes."""
        agents = []
        
        # Registrar 3 agentes
        for i in range(3):
            agent = TestAgent(self.db_dir)
            agent.agent_id = f"multi_agent_{i}"
            agents.append(agent)
            self.orchestrator.register_agent(agent, auto_start=True, cycle_interval=0.1)
        
        time.sleep(0.3)
        
        # Verificar que todos están corriendo
        for i in range(3):
            instance = self.orchestrator.agents[f"multi_agent_{i}"]
            self.assertTrue(instance.thread.is_alive())
        
        # Detener todos
        for i in range(3):
            self.orchestrator.stop_agent(f"multi_agent_{i}")
        
        time.sleep(0.2)
        
        # Verificar que todos están detenidos
        for i in range(3):
            instance = self.orchestrator.agents[f"multi_agent_{i}"]
            self.assertFalse(instance.thread.is_alive())
    
    def test_error_handling_in_cycle(self):
        """Test manejo de errores en ciclos de agentes."""
        agent = TestAgent(self.db_dir, fail_after_cycles=2)
        self.orchestrator.register_agent(agent, auto_start=True, cycle_interval=0.1)
        
        time.sleep(0.5)  # Esperar a que falle
        
        instance = self.orchestrator.agents["test_agent"]
        
        # El agente debe seguir corriendo a pesar del error
        self.assertTrue(instance.thread.is_alive())
        self.assertGreater(instance.error_count, 0)
        
        self.orchestrator.stop_agent("test_agent")


if __name__ == "__main__":
    print("🎛️ Tests Agent Orchestrator - SUITE SOBERANA")
    print("=" * 50)
    
    unittest.main(verbosity=2, exit=False)
    
    print("\n✅ Tests completados")
