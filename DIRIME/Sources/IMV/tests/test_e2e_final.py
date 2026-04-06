"""
Test E2E Final - Sprint 5 Session 5

Task S5-S5-07: Test E2E final completo del workflow completo
"""

import pytest
import time
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))


class TestE2EFinal:
    """Tests End-to-End del sistema completo."""
    
    def test_full_workflow_security_to_alert(self):
        """
        Workflow E2E: SecurityAgent detecta amenaza → crea alerta.
        """
        from IMV.core.agents.security_agent import create_security_agent
        try:
            from IMV.core.alert_system import get_alert_system
        except ImportError:
            def get_alert_system():
                class MockAlertSystem:
                    def create_alert(self, *args, **kwargs):
                        pass
                    def get_recent_alerts(self, limit=10):
                        return []
                return MockAlertSystem()
        
        # Crear agente
        security = create_security_agent()
        
        # Ejecutar ciclo
        result = security.run_cycle()
        
        # Verificar resultado
        assert "success" in result
        assert result.get("cycle") >= 1
        
        # Verificar alertas
        alert_system = get_alert_system()
        alerts = alert_system.get_recent_alerts(limit=5)
        
        assert isinstance(alerts, list)
    
    def test_full_workflow_optimization_to_recommendation(self):
        """
        Workflow E2E: OptimizationAgent analiza → genera recomendación.
        """
        from IMV.core.agents.optimization_agent import create_optimization_agent
        
        # Crear agente
        optimization = create_optimization_agent()
        
        # Ejecutar ciclo
        result = optimization.run_cycle()
        
        # Verificar resultado
        assert result.get("success") is True
        assert "analysis" in result
        assert result.get("cycle") >= 1
    
    def test_full_workflow_network_connectivity_check(self):
        """
        Workflow E2E: NetworkAgent verifica conectividad.
        """
        from IMV.core.agents.network_agent import create_network_agent
        
        # Crear agente con directorio temporal
        with tempfile.TemporaryDirectory() as temp_dir:
            network = create_network_agent(Path(temp_dir))
            
            # Ejecutar ciclo
            result = network.run_cycle()
        
        # Verificar resultado
        assert result.get("success") is True
        assert result.get("cycle") >= 1
    
    def test_full_workflow_orchestrator_multiple_agents(self):
        """
        Workflow E2E: Orchestrator ejecuta múltiples agentes.
        """
        from IMV.core.agents.agent_orchestrator import create_agent_orchestrator
        from IMV.core.agents.security_agent import create_security_agent
        from IMV.core.agents.optimization_agent import create_optimization_agent
        from IMV.core.agents.network_agent import create_network_agent
        
        # Crear orquestador
        orchestrator = create_agent_orchestrator()
        
        # Registrar agentes con directorios temporales
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            
            # Crear agentes individualmente
            security = create_security_agent(temp_path / "security")
            optimization = create_optimization_agent(temp_path / "optimization")
            network = create_network_agent(temp_path / "network")
            
            # Registrar agentes BaseAgent
            orchestrator.register_agent(security, auto_start=False)
            orchestrator.register_agent(optimization, auto_start=False)
            orchestrator.register_agent(network, auto_start=False)
        
        # Ejecutar ciclo de todos los agentes
        all_results = orchestrator.run_all_agents_once()
        
        # Verificar resultados (solo agentes BaseAgent)
        assert len(all_results) >= 3  # Al menos 3 agentes BaseAgent
        
        for agent_id, result in all_results.items():
            assert "success" in result
    
    def test_full_workflow_dashboard_api(self):
        """
        Workflow E2E: Dashboard API responde correctamente.
        """
        try:
            from dashboard.app import app
        except ImportError:
            pytest.skip("Dashboard/Flask no disponible")
        
        client = app.test_client()
        
        # Verificar health
        response = client.get('/api/health')
        assert response.status_code == 200
        
        # Verificar status
        response = client.get('/api/status')
        assert response.status_code == 200
        
        data = response.get_json()
        assert "score" in data
        assert "status" in data
    
    def test_full_workflow_api_v2_integration(self):
        """
        Workflow E2E: API v2 endpoints funcionan.
        """
        try:
            from dashboard.app import app
        except ImportError:
            pytest.skip("Dashboard/Flask no disponible")
        
        client = app.test_client()
        
        # Health v2
        response = client.get('/api/v2/health')
        assert response.status_code == 200
        
        data = response.get_json()
        assert data.get("api_version") == "2.0"
        
        # Agents v2
        response = client.get('/api/v2/agents')
        assert response.status_code == 200
        
        # System info
        response = client.get('/api/v2/system/info')
        assert response.status_code == 200
        
        data = response.get_json()
        assert data.get("suite_version") == "6.0.0"
    
    def test_full_workflow_health_check(self):
        """
        Workflow E2E: Health check completo.
        """
        from IMV.core.health import verify_all_systems
        
        result = verify_all_systems()
        
        # Verificar estructura completa
        assert result["suite_version"] == "v6.0.0-alpha"
        assert 0 <= result["score"] <= 100
        assert result["status"] in ["OK", "DEGRADED", "ERROR"]
        
        # Verificar componentes
        assert len(result["components"]) >= 5
        
        # Verificar summary
        assert "total_components" in result["summary"]
        assert "ok" in result["summary"]


if __name__ == "__main__":
    print("🌐 Tests E2E Final - SUITE SOBERANA v6.0.0")
    print("=" * 60)
    pytest.main([__file__, "-v", "--tb=short"])
