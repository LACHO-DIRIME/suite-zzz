"""
Session 5 - S1: Tests Optimization Agent
Tests unitarios para OptimizationAgent.

Sprint 5 Session 1 - Task S5-S1-23
"""

import unittest
import tempfile
import shutil
import time
from pathlib import Path
from typing import Dict, Any

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from IMV.core.agents.optimization_agent import OptimizationAgent, create_optimization_agent
from IMV.core.agents.base_agent import AgentStatus, AgentAction


class TestOptimizationAgent(unittest.TestCase):
    """Tests para OptimizationAgent."""
    
    def setUp(self):
        """Configurar entorno de test."""
        self.temp_dir = tempfile.mkdtemp()
        self.db_dir = Path(self.temp_dir)
        self.agent = create_optimization_agent(self.db_dir)
    
    def tearDown(self):
        """Limpiar después de test."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_initialization(self):
        """Test inicialización de OptimizationAgent."""
        self.assertEqual(self.agent.agent_id, "optimization_agent")
        self.assertEqual(self.agent.status, AgentStatus.IDLE)
        self.assertEqual(len(self.agent._optimizations_applied), 0)
        self.assertTrue(self.agent.db_path.exists())
    
    def test_optimization_tables_created(self):
        """Test creación de tablas de optimización."""
        import sqlite3
        conn = sqlite3.connect(str(self.agent.db_path))
        cursor = conn.cursor()
        
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cursor.fetchall()]
        
        # Verificar tablas base
        self.assertIn("observations", tables)
        self.assertIn("actions", tables)
        self.assertIn("agent_metrics", tables)
        
        # Verificar tablas de optimización específicas
        self.assertIn("system_metrics", tables)
        self.assertIn("optimization_suggestions", tables)
        
        conn.close()
    
    def test_thresholds_configured(self):
        """Test que los umbrales están configurados."""
        self.assertIn("cpu_critical", self.agent.thresholds)
        self.assertIn("cpu_warning", self.agent.thresholds)
        self.assertIn("memory_critical", self.agent.thresholds)
        self.assertIn("memory_warning", self.agent.thresholds)
        self.assertIn("disk_critical", self.agent.thresholds)
        self.assertIn("disk_warning", self.agent.thresholds)
        
        # Verificar valores
        self.assertEqual(self.agent.thresholds["cpu_critical"], 90.0)
        self.assertEqual(self.agent.thresholds["memory_critical"], 85.0)
    
    def test_collect_system_metrics(self):
        """Test recolección de métricas del sistema."""
        metrics = self.agent._collect_system_metrics()
        
        self.assertIn("timestamp", metrics)
        self.assertIn("cpu_percent", metrics)
        self.assertIn("memory_percent", metrics)
        self.assertIn("disk_percent", metrics)
        self.assertIn("memory_available_mb", metrics)
        self.assertIn("load_avg_1m", metrics)
        
        # Los valores deben ser números
        self.assertIsInstance(metrics["cpu_percent"], (int, float))
        self.assertIsInstance(metrics["memory_percent"], (int, float))
    
    def test_detect_issues_cpu_critical(self):
        """Test detección de CPU crítico."""
        metrics = {
            "cpu_percent": 95.0,
            "memory_percent": 50.0,
            "disk_percent": 50.0
        }
        
        issues = self.agent._detect_issues(metrics)
        
        self.assertTrue(any("CPU crítico" in issue for issue in issues))
    
    def test_detect_issues_memory_warning(self):
        """Test detección de memoria alta."""
        metrics = {
            "cpu_percent": 50.0,
            "memory_percent": 75.0,
            "disk_percent": 50.0
        }
        
        issues = self.agent._detect_issues(metrics)
        
        self.assertTrue(any("Memoria alta" in issue for issue in issues))
    
    def test_detect_issues_no_issues(self):
        """Test cuando no hay problemas."""
        metrics = {
            "cpu_percent": 30.0,
            "memory_percent": 40.0,
            "disk_percent": 50.0
        }
        
        issues = self.agent._detect_issues(metrics)
        
        self.assertEqual(len(issues), 0)
    
    def test_analyze_structure(self):
        """Test estructura del método analyze."""
        context = {
            "system_metrics": {
                "cpu_percent": 80.0,
                "memory_percent": 60.0,
                "disk_percent": 70.0
            },
            "metrics_history": []
        }
        
        result = self.agent.analyze(context)
        
        self.assertIsInstance(result, dict)
        self.assertIn("has_issues", result)
        self.assertIn("priority", result)
        self.assertIn("recommendations", result)
    
    def test_act_no_recommendations(self):
        """Test act() sin recomendaciones."""
        analysis = {
            "has_issues": False,
            "priority": "low",
            "recommendations": []
        }
        
        action = self.agent.act(analysis)
        
        self.assertIsInstance(action, AgentAction)
        self.assertEqual(action.action_type, "monitoring")
        self.assertEqual(action.target, "system_resources")
    
    def test_act_with_low_confidence(self):
        """Test act() con baja confianza (solo sugerir)."""
        analysis = {
            "has_issues": True,
            "priority": "medium",
            "recommendations": [
                {
                    "action": "clear_cache",
                    "resource": "memory",
                    "confidence": 0.5,  # Baja confianza
                    "auto_apply": False,
                    "expected_improvement": "Free up memory"
                }
            ]
        }
        
        action = self.agent.act(analysis)
        
        self.assertEqual(action.action_type, "optimization_suggested")
        self.assertFalse(action.executed)  # No se ejecutó por baja confianza
    
    def test_act_with_high_confidence(self):
        """Test act() con alta confianza (aplicar)."""
        analysis = {
            "has_issues": True,
            "priority": "high",
            "recommendations": [
                {
                    "action": "clear_cache",
                    "resource": "memory",
                    "confidence": 0.9,  # Alta confianza
                    "auto_apply": True,
                    "expected_improvement": "Free up memory"
                }
            ]
        }
        
        action = self.agent.act(analysis)
        
        self.assertEqual(action.action_type, "optimization_applied")
        self.assertTrue(action.executed)  # Se ejecutó por alta confianza
    
    def test_run_cycle(self):
        """Test ejecución de ciclo completo."""
        result = self.agent.run_cycle()
        
        self.assertIsInstance(result, dict)
        self.assertIn("success", result)
        self.assertIn("cycle", result)
        
        if result["success"]:
            self.assertIn("action", result)
            self.assertIn("analysis", result)
    
    def test_get_optimization_history_empty(self):
        """Test historial de optimizaciones vacío."""
        history = self.agent.get_optimization_history()
        
        self.assertIsInstance(history, list)
        self.assertEqual(len(history), 0)
    
    def test_persist_metrics(self):
        """Test persistencia de métricas."""
        metrics = {
            "timestamp": time.time(),
            "cpu_percent": 45.0,
            "memory_percent": 60.0,
            "disk_percent": 70.0,
            "memory_available_mb": 2048.0,
            "load_avg_1m": 0.5
        }
        
        self.agent._persist_metrics(metrics)
        
        # Verificar que se persistió
        import sqlite3
        conn = sqlite3.connect(str(self.agent.db_path))
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM system_metrics")
        count = cursor.fetchone()[0]
        conn.close()
        
        self.assertGreater(count, 0)


class TestOptimizationAgentIntegration(unittest.TestCase):
    """Tests de integración para OptimizationAgent."""
    
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.agent = create_optimization_agent(Path(self.temp_dir))
    
    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_multiple_cycles(self):
        """Test múltiples ciclos consecutivos."""
        for i in range(3):
            result = self.agent.run_cycle()
            self.assertIsInstance(result, dict)
            self.assertEqual(self.agent._cycle_count, i + 1)
    
    def test_metrics_history_accumulation(self):
        """Test acumulación de historial de métricas."""
        initial_len = len(self.agent._metrics_history)
        
        # Ejecutar varios ciclos
        for _ in range(5):
            self.agent.run_cycle()
        
        # El historial debe haber crecido
        self.assertGreater(len(self.agent._metrics_history), initial_len)
    
    def test_apply_optimization_clear_cache(self):
        """Test aplicar optimización clear_cache."""
        result = self.agent._apply_optimization("clear_cache", "memory")
        
        self.assertTrue(result["success"])
        self.assertIn("Garbage collection", result["message"])


if __name__ == "__main__":
    print("⚡ Tests Optimization Agent - SUITE SOBERANA")
    print("=" * 50)
    
    unittest.main(verbosity=2, exit=False)
    
    print("\n✅ Tests completados")
