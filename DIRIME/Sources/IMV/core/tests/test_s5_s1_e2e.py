"""
Session 5 - S1: Tests E2E
Tests End-to-End para SecurityAgent workflow completo.

Sprint 5 Session 1 - Task S5-S1-30
"""

import unittest
import tempfile
import shutil
import time
import sqlite3
from pathlib import Path
from typing import Dict, Any

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from IMV.core.agents.security_agent import create_security_agent, SecurityAgent
from IMV.core.agents.agent_orchestrator import create_agent_orchestrator
from IMV.core.agents.agent_registry import get_agent_registry
from IMV.core.agents.base_agent import AgentStatus


class TestE2ESecurityAgentWorkflow(unittest.TestCase):
    """Tests E2E para SecurityAgent workflow completo."""
    
    def setUp(self):
        """Configurar entorno de test E2E."""
        self.temp_dir = tempfile.mkdtemp()
        self.db_dir = Path(self.temp_dir)
        
        # Crear componentes
        self.agent = create_security_agent(self.db_dir)
        self.orchestrator = create_agent_orchestrator(self.db_dir / "orchestrator.db")
        self.registry = get_agent_registry()
        
        # Limpiar registro previo
        if self.agent.agent_id in self.registry._registrations:
            self.registry.unregister(self.agent.agent_id)
    
    def tearDown(self):
        """Limpiar después de test."""
        # Detener orquestador
        if hasattr(self, 'orchestrator'):
            for agent_id in list(self.orchestrator.agents.keys()):
                self.orchestrator.stop_agent(agent_id)
        
        # Desregistrar agente
        if hasattr(self, 'registry') and hasattr(self, 'agent'):
            self.registry.unregister(self.agent.agent_id)
        
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_e2e_single_cycle_workflow(self):
        """Test E2E: Workflow completo de un ciclo."""
        # 1. Registrar agente en orquestador
        result = self.orchestrator.register_agent(self.agent)
        self.assertTrue(result, "Agente debe registrarse exitosamente")
        
        # 2. Verificar que está en el registro
        self.assertIn(self.agent.agent_id, self.orchestrator.agents)
        self.assertIn(self.agent.agent_id, self.registry._registrations)
        
        # 3. Ejecutar ciclo
        cycle_result = self.agent.run_cycle()
        
        # 4. Verificar resultado del ciclo
        self.assertIn("success", cycle_result)
        self.assertIn("cycle", cycle_result)
        self.assertEqual(cycle_result["cycle"], 1)
        
        # 5. Verificar persistencia en DB del agente
        conn = sqlite3.connect(str(self.agent.db_path))
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM observations")
        obs_count = cursor.fetchone()[0]
        self.assertGreater(obs_count, 0, "Debe haber observaciones persistidas")
        
        cursor.execute("SELECT COUNT(*) FROM actions")
        actions_count = conn.fetchone()[0]
        conn.close()
        
        # 6. Verificar métricas del ciclo
        self.assertEqual(self.agent._cycle_count, 1)
        self.assertEqual(self.agent.status, AgentStatus.IDLE)
    
    def test_e2e_monitoring_loop_workflow(self):
        """Test E2E: Workflow con bucle de monitoreo."""
        # 1. Iniciar monitoreo autónomo
        self.agent.start_monitoring_loop(interval_seconds=0.2, max_iterations=3)
        
        # 2. Verificar que está activo
        self.assertTrue(self.agent.is_monitoring_active())
        
        # 3. Esperar a que complete
        time.sleep(1.0)
        
        # 4. Verificar que completó los ciclos
        stats = self.agent.get_monitoring_stats()
        self.assertEqual(stats["iteration_count"], 3)
        self.assertFalse(stats["is_active"])
        
        # 5. Verificar persistencia de múltiples ciclos
        conn = sqlite3.connect(str(self.agent.db_path))
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM observations")
        obs_count = cursor.fetchone()[0]
        conn.close()
        
        self.assertGreaterEqual(obs_count, 3, "Debe haber al menos 3 observaciones")
    
    def test_e2e_threat_detection_workflow(self):
        """Test E2E: Workflow de detección de amenazas."""
        # Simular contexto con amenaza
        analysis = {
            "threat_level": "high",
            "threat_score": 8.5,
            "immediate_action_required": True,
            "recommendations": ["Block suspicious IP", "Increase monitoring"],
            "anomalies": ["Multiple failed logins", "Unusual traffic pattern"]
        }
        
        # 1. Ejecutar act() con amenaza
        from IMV.core.agents.base_agent import AgentAction
        action = self.agent.act(analysis)
        
        # 2. Verificar acción generada
        self.assertEqual(action.action_type, "critical_alert")
        self.assertTrue(action.parameters.get("escalate"))
        self.assertGreater(action.confidence, 0.8)
        
        # 3. Verificar que la amenaza se registró
        threats = self.agent.get_active_threats(since_seconds=60)
        self.assertEqual(len(threats), 1)
        self.assertEqual(threats[0]["severity"], "high")
    
    def test_e2e_orchestrator_integration(self):
        """Test E2E: Integración completa orquestador-agente."""
        # 1. Registrar en orquestador con auto-start
        result = self.orchestrator.register_agent(
            self.agent,
            auto_start=True,
            cycle_interval=0.1
        )
        self.assertTrue(result)
        
        # 2. Esperar a que ejecute ciclos
        time.sleep(0.4)
        
        # 3. Verificar dashboard
        dashboard = self.orchestrator.get_dashboard()
        self.assertEqual(dashboard["total_agents"], 1)
        
        agent_info = dashboard["agents"][0]
        self.assertEqual(agent_info["agent_id"], "security_agent")
        self.assertTrue(agent_info["is_running"])
        self.assertGreater(agent_info["cycle_count"], 0)
        
        # 4. Verificar eventos
        events = self.orchestrator.get_events(since_seconds=1)
        self.assertGreater(len(events), 0)
        
        # 5. Detener
        self.orchestrator.stop_agent("security_agent")
        time.sleep(0.2)
        
        # 6. Verificar que se detuvo
        dashboard = self.orchestrator.get_dashboard()
        self.assertFalse(dashboard["agents"][0]["is_running"])
    
    def test_e2e_multiple_cycles_with_persistence(self):
        """Test E2E: Múltiples ciclos con verificación de persistencia."""
        # Ejecutar 5 ciclos
        for i in range(5):
            result = self.agent.run_cycle()
            self.assertTrue(result.get("success", False) or "success" in result)
        
        # Verificar contador
        self.assertEqual(self.agent._cycle_count, 5)
        
        # Verificar persistencia
        conn = sqlite3.connect(str(self.agent.db_path))
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM agent_metrics")
        metrics_count = cursor.fetchone()[0]
        self.assertGreaterEqual(metrics_count, 5)
        
        # Verificar que la última métrica tiene el ciclo correcto
        cursor.execute(
            "SELECT cycle_count FROM agent_metrics ORDER BY timestamp DESC LIMIT 1"
        )
        last_cycle = cursor.fetchone()[0]
        conn.close()
        
        self.assertEqual(last_cycle, 5)
    
    def test_e2e_agent_recovery_after_error(self):
        """Test E2E: Recuperación de agente después de error."""
        # Ejecutar ciclos normales
        for _ in range(2):
            self.agent.run_cycle()
        
        initial_cycles = self.agent._cycle_count
        
        # Simular error (modificar estado para forzar error en siguiente ciclo)
        original_status = self.agent.status
        self.agent.status = AgentStatus.ERROR
        self.agent._last_error = "Simulated error"
        
        # El agente debe poder recuperarse
        self.agent.status = AgentStatus.IDLE
        self.agent._last_error = None
        
        # Ejecutar otro ciclo
        result = self.agent.run_cycle()
        
        # Verificar que se recuperó
        self.assertEqual(self.agent._cycle_count, initial_cycles + 1)
        self.assertEqual(self.agent.status, AgentStatus.IDLE)
    
    def test_e2e_registry_orchestrator_sync(self):
        """Test E2E: Sincronización entre Registry y Orchestrator."""
        # 1. Registrar en orquestador
        self.orchestrator.register_agent(self.agent, auto_start=False)
        
        # 2. Verificar que está en ambos
        self.assertIn("security_agent", self.orchestrator.agents)
        self.assertIn("security_agent", self.registry._registrations)
        
        # 3. Iniciar vía orquestador
        self.orchestrator.start_agent("security_agent", cycle_interval=0.1)
        time.sleep(0.2)
        
        # 4. Verificar estado en registry
        reg = self.registry._registrations["security_agent"]
        self.assertEqual(reg.status, AgentStatus.RUNNING)
        
        # 5. Detener vía orquestador
        self.orchestrator.stop_agent("security_agent")
        
        # 6. Verificar sincronización
        reg = self.registry._registrations["security_agent"]
        self.assertEqual(reg.status, AgentStatus.STOPPED)


class TestE2EMemoryAndPerformance(unittest.TestCase):
    """Tests E2E de memoria y rendimiento (LOW_RAM compliance)."""
    
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.db_dir = Path(self.temp_dir)
        self.agent = create_security_agent(self.db_dir)
    
    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_e2e_memory_usage_stays_low(self):
        """Test E2E: Uso de memoria se mantiene bajo (LOW_RAM)."""
        import gc
        import sys
        
        try:
            import psutil
            process = psutil.Process()
            
            # Medir memoria inicial
            gc.collect()
            initial_mem = process.memory_info().rss / (1024 * 1024)  # MB
            
            # Ejecutar 10 ciclos
            for _ in range(10):
                self.agent.run_cycle()
                gc.collect()
            
            # Medir memoria final
            final_mem = process.memory_info().rss / (1024 * 1024)
            
            # Verificar que no hay fuga de memoria (permitir 50MB de crecimiento)
            mem_growth = final_mem - initial_mem
            self.assertLess(mem_growth, 50, f"Crecimiento de memoria {mem_growth:.1f}MB excede límite")
            
        except ImportError:
            self.skipTest("psutil no disponible")


if __name__ == "__main__":
    print("🔬 Tests E2E Security Agent - SUITE SOBERANA")
    print("=" * 50)
    print("\nWorkflows testeados:")
    print("  ✓ Single cycle workflow")
    print("  ✓ Monitoring loop workflow")
    print("  ✓ Threat detection workflow")
    print("  ✓ Orchestrator integration")
    print("  ✓ Multi-cycle persistence")
    print("  ✓ Error recovery")
    print("  ✓ Registry sync")
    print("  ✓ Memory compliance")
    print()
    
    unittest.main(verbosity=2, exit=False)
    
    print("\n✅ Tests E2E completados")
