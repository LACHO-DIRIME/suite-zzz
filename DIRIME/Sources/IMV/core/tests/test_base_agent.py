"""
Session 5 - S1: Tests Base Agent
Tests unitarios para la clase abstracta BaseAgent.

Sprint 5 Session 1 - Task S5-S1-06
"""

import unittest
import tempfile
import shutil
from pathlib import Path
from typing import Dict, Any

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from IMV.core.agents.base_agent import BaseAgent, AgentStatus, AgentObservation, AgentAction


class TestAgent(BaseAgent):
    """Agente concreto para testing."""
    agent_id = "test_agent"
    
    def analyze(self, context: Dict[str, Any]) -> Dict[str, Any]:
        return {"test_analysis": True, "context_keys": list(context.keys())}
    
    def act(self, analysis: Dict[str, Any]) -> AgentAction:
        return AgentAction(
            action_type="test_action",
            target="test_target",
            parameters={"result": "success"},
            timestamp=0,
            llm_reasoning="Test reasoning",
            confidence=0.9,
            executed=True,
            result={"status": "ok"}
        )


class TestBaseAgent(unittest.TestCase):
    """Tests para BaseAgent."""
    
    def setUp(self):
        """Configurar entorno de test."""
        self.temp_dir = tempfile.mkdtemp()
        self.db_dir = Path(self.temp_dir)
    
    def tearDown(self):
        """Limpiar después de test."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_initialization(self):
        """Test inicialización de agente."""
        agent = TestAgent(self.db_dir)
        
        self.assertEqual(agent.agent_id, "test_agent")
        self.assertEqual(agent.status, AgentStatus.IDLE)
        self.assertEqual(agent._cycle_count, 0)
        self.assertTrue(agent.db_path.exists())
    
    def test_database_creation(self):
        """Test creación de base de datos."""
        agent = TestAgent(self.db_dir)
        
        # Verificar que las tablas existen
        import sqlite3
        conn = sqlite3.connect(str(agent.db_path))
        cursor = conn.cursor()
        
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cursor.fetchall()]
        
        self.assertIn("observations", tables)
        self.assertIn("actions", tables)
        self.assertIn("agent_metrics", tables)
        
        conn.close()
    
    def test_run_cycle(self):
        """Test ejecución de ciclo completo."""
        agent = TestAgent(self.db_dir)
        result = agent.run_cycle()
        
        self.assertTrue(result["success"])
        self.assertEqual(result["cycle"], 1)
        self.assertIn("elapsed_seconds", result)
        self.assertIn("action", result)
        self.assertIn("analysis", result)
        
        # Verificar que se incrementó el contador
        self.assertEqual(agent._cycle_count, 1)
    
    def test_get_status(self):
        """Test obtención de estado."""
        agent = TestAgent(self.db_dir)
        status = agent.get_status()
        
        self.assertEqual(status["agent_id"], "test_agent")
        self.assertEqual(status["status"], "idle")
        self.assertEqual(status["cycle_count"], 0)
        self.assertIsNone(status["last_error"])
    
    def test_persistence(self):
        """Test persistencia en SQLite."""
        agent = TestAgent(self.db_dir)
        agent.run_cycle()
        
        # Verificar que se persistieron datos
        import sqlite3
        conn = sqlite3.connect(str(agent.db_path))
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM observations")
        obs_count = cursor.fetchone()[0]
        self.assertGreater(obs_count, 0)
        
        cursor.execute("SELECT COUNT(*) FROM actions")
        act_count = cursor.fetchone()[0]
        self.assertGreater(act_count, 0)
        
        conn.close()
    
    def test_error_handling(self):
        """Test manejo de errores en ciclo."""
        
        class ErrorAgent(BaseAgent):
            agent_id = "error_agent"
            
            def analyze(self, context: Dict[str, Any]) -> Dict[str, Any]:
                raise ValueError("Test error")
            
            def act(self, analysis: Dict[str, Any]) -> AgentAction:
                return AgentAction(
                    action_type="error_action",
                    target="error_target",
                    parameters={},
                    timestamp=0
                )
        
        agent = ErrorAgent(self.db_dir)
        result = agent.run_cycle()
        
        self.assertFalse(result["success"])
        self.assertEqual(agent.status, AgentStatus.ERROR)
        self.assertIsNotNone(agent._last_error)
    
    def test_agent_observation(self):
        """Test dataclass AgentObservation."""
        obs = AgentObservation(
            timestamp=1234567890.0,
            sensor_data={"cpu": 50.0},
            context="test_context",
            priority=8
        )
        
        self.assertEqual(obs.timestamp, 1234567890.0)
        self.assertEqual(obs.sensor_data["cpu"], 50.0)
        self.assertEqual(obs.context, "test_context")
        self.assertEqual(obs.priority, 8)
        
        # Test to_dict
        d = obs.to_dict()
        self.assertEqual(d["priority"], 8)
    
    def test_agent_action(self):
        """Test dataclass AgentAction."""
        action = AgentAction(
            action_type="security_alert",
            target="admin",
            parameters={"level": "high"},
            timestamp=1234567890.0,
            llm_reasoning="Suspicious activity detected",
            confidence=0.85,
            executed=True,
            result={"alert_id": 123}
        )
        
        self.assertEqual(action.action_type, "security_alert")
        self.assertEqual(action.confidence, 0.85)
        self.assertTrue(action.executed)
        
        # Test to_dict
        d = action.to_dict()
        self.assertEqual(d["confidence"], 0.85)
        self.assertTrue(d["executed"])


class TestAgentStatus(unittest.TestCase):
    """Tests para AgentStatus enum."""
    
    def test_status_values(self):
        """Test valores de estado."""
        self.assertEqual(AgentStatus.IDLE.value, "idle")
        self.assertEqual(AgentStatus.RUNNING.value, "running")
        self.assertEqual(AgentStatus.PAUSED.value, "paused")
        self.assertEqual(AgentStatus.ERROR.value, "error")
        self.assertEqual(AgentStatus.STOPPED.value, "stopped")
    
    def test_status_transitions(self):
        """Test transiciones de estado."""
        agent = TestAgent()
        
        # Estado inicial
        self.assertEqual(agent.status, AgentStatus.IDLE)
        
        # Durante ciclo
        # (El estado cambia a RUNNING y luego vuelve a IDLE)
        agent.run_cycle()
        self.assertEqual(agent.status, AgentStatus.IDLE)


if __name__ == "__main__":
    print("🧪 Tests Base Agent - SUITE SOBERANA")
    print("=" * 50)
    
    # Ejecutar tests
    unittest.main(verbosity=2, exit=False)
    
    print("\n✅ Tests completados")
