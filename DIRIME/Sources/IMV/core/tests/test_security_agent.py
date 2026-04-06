"""
Session 5 - S1: Tests Security Agent
Tests unitarios para SecurityAgent.

Sprint 5 Session 1 - Task S5-S1-15
"""

import unittest
import tempfile
import shutil
import time
from pathlib import Path
from typing import Dict, Any

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from IMV.core.agents.security_agent import SecurityAgent, create_security_agent
from IMV.core.agents.base_agent import AgentStatus, AgentAction


class TestSecurityAgent(unittest.TestCase):
    """Tests para SecurityAgent."""
    
    def setUp(self):
        """Configurar entorno de test."""
        self.temp_dir = tempfile.mkdtemp()
        self.db_dir = Path(self.temp_dir)
        self.agent = create_security_agent(self.db_dir)
    
    def tearDown(self):
        """Limpiar después de test."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_initialization(self):
        """Test inicialización de SecurityAgent."""
        self.assertEqual(self.agent.agent_id, "security_agent")
        self.assertEqual(self.agent.status, AgentStatus.IDLE)
        self.assertEqual(self.agent.threat_level, "normal")
        self.assertEqual(len(self.agent.active_threats), 0)
        self.assertTrue(self.agent.db_path.exists())
    
    def test_security_tables_created(self):
        """Test creación de tablas de seguridad."""
        import sqlite3
        conn = sqlite3.connect(str(self.agent.db_path))
        cursor = conn.cursor()
        
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cursor.fetchall()]
        
        # Verificar tablas base
        self.assertIn("observations", tables)
        self.assertIn("actions", tables)
        self.assertIn("agent_metrics", tables)
        
        # Verificar tablas de seguridad específicas
        self.assertIn("security_threats", tables)
        self.assertIn("security_logs", tables)
        
        conn.close()
    
    def test_gather_context(self):
        """Test recolección de contexto de seguridad."""
        context = self.agent._gather_context()
        
        self.assertIn("security_data", context)
        self.assertIn("system_metrics", context)
        self.assertIn("timestamp", context)
        
        security_data = context["security_data"]
        self.assertIn("failed_logins_last_hour", security_data)
        self.assertIn("suspicious_ips", security_data)
        self.assertIn("system_alerts", security_data)
        
        system_metrics = context["system_metrics"]
        self.assertIn("cpu_percent", system_metrics)
        self.assertIn("memory_percent", system_metrics)
        self.assertIn("disk_usage", system_metrics)
    
    def test_analyze_structure(self):
        """Test estructura del método analyze."""
        context = self.agent._gather_context()
        
        # El método analyze debe devolver un diccionario
        result = self.agent.analyze(context)
        
        self.assertIsInstance(result, dict)
        # Si hay error de LLM, debe tener campo error
        # Si es exitoso, debe tener threat_level
        self.assertTrue(
            "error" in result or "threat_level" in result
        )
    
    def test_act_structure(self):
        """Test estructura del método act."""
        analysis = {
            "threat_level": "normal",
            "threat_score": 3.0,
            "immediate_action_required": False,
            "recommendations": ["Continue monitoring"]
        }
        
        action = self.agent.act(analysis)
        
        self.assertIsInstance(action, AgentAction)
        self.assertEqual(action.action_type, "standard_monitoring")
        self.assertEqual(action.target, "security_system")
        self.assertTrue(action.executed)
    
    def test_act_critical_threat(self):
        """Test act() con amenaza crítica."""
        analysis = {
            "threat_level": "critical",
            "threat_score": 9.5,
            "immediate_action_required": True,
            "recommendations": ["Block IP immediately"]
        }
        
        action = self.agent.act(analysis)
        
        self.assertEqual(action.action_type, "critical_alert")
        self.assertIn("escalate", action.parameters)
        self.assertTrue(action.parameters["escalate"])
    
    def test_act_high_threat(self):
        """Test act() con amenaza alta."""
        analysis = {
            "threat_level": "high",
            "threat_score": 7.0,
            "immediate_action_required": False,
            "recommendations": ["Increase monitoring"]
        }
        
        action = self.agent.act(analysis)
        
        self.assertEqual(action.action_type, "high_alert")
        self.assertIn("increase_monitoring", action.parameters)
    
    def test_run_cycle(self):
        """Test ejecución de ciclo completo."""
        result = self.agent.run_cycle()
        
        self.assertIsInstance(result, dict)
        self.assertIn("success", result)
        self.assertIn("cycle", result)
        
        if result["success"]:
            self.assertIn("action", result)
            self.assertIn("analysis", result)
    
    def test_get_active_threats_empty(self):
        """Test obtener amenazas activas (vacío)."""
        threats = self.agent.get_active_threats()
        
        self.assertIsInstance(threats, list)
        self.assertEqual(len(threats), 0)
    
    def test_monitoring_stats(self):
        """Test estadísticas de monitoreo."""
        stats = self.agent.get_monitoring_stats()
        
        self.assertIn("is_active", stats)
        self.assertIn("iteration_count", stats)
        self.assertIn("agent_status", stats)
        self.assertIn("active_threats", stats)
        self.assertIn("threat_level", stats)
        
        self.assertFalse(stats["is_active"])
        self.assertEqual(stats["agent_status"], "idle")
    
    def test_is_monitoring_active_false(self):
        """Test is_monitoring_active() cuando no hay bucle."""
        self.assertFalse(self.agent.is_monitoring_active())


class TestSecurityAgentThresholds(unittest.TestCase):
    """Tests para umbrales de seguridad."""
    
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.agent = create_security_agent(Path(self.temp_dir))
    
    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_thresholds_configured(self):
        """Test que los umbrales están configurados."""
        self.assertIn("failed_login_attempts", self.agent.thresholds)
        self.assertIn("suspicious_ips", self.agent.thresholds)
        self.assertIn("anomaly_score", self.agent.thresholds)
        
        self.assertEqual(self.agent.thresholds["failed_login_attempts"], 5)
        self.assertEqual(self.agent.thresholds["suspicious_ips"], 3)
        self.assertEqual(self.agent.thresholds["anomaly_score"], 0.7)


class TestSecurityAgentIntegration(unittest.TestCase):
    """Tests de integración para SecurityAgent."""
    
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.agent = create_security_agent(Path(self.temp_dir))
    
    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_multiple_cycles(self):
        """Test múltiples ciclos consecutivos."""
        for i in range(3):
            result = self.agent.run_cycle()
            self.assertIsInstance(result, dict)
            # Cada ciclo debe incrementar el contador
            self.assertEqual(self.agent._cycle_count, i + 1)
    
    def test_threat_level_transitions(self):
        """Test transiciones de nivel de amenaza."""
        # Inicialmente normal
        self.assertEqual(self.agent.threat_level, "normal")
        
        # Simular amenaza alta
        analysis = {
            "threat_level": "high",
            "threat_score": 7.0,
            "immediate_action_required": False,
            "recommendations": []
        }
        
        self.agent.act(analysis)
        self.assertEqual(self.agent.threat_level, "high")
        
        # Verificar que se agregó a active_threats
        self.assertEqual(len(self.agent.active_threats), 1)


if __name__ == "__main__":
    print("🔒 Tests Security Agent - SUITE SOBERANA")
    print("=" * 50)
    
    unittest.main(verbosity=2, exit=False)
    
    print("\n✅ Tests completados")
