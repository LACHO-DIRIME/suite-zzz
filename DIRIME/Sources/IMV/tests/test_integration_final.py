"""
Integration Test - Sprint 5 Session 5

Task S5-S5-06: Integración total - verify_all_systems()
"""

import pytest
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))


class TestIntegration:
    """Tests de integración de todo el sistema."""
    
    def test_all_agents_registered(self):
        """Test que todos los agentes están registrados."""
        from IMV.core.agents.agent_registry import get_agent_registry
        from IMV.core.agents.agent_orchestrator import AgentOrchestrator
        from IMV.core.agents.security_agent import create_security_agent
        from IMV.core.agents.optimization_agent import create_optimization_agent
        from IMV.core.agents.network_agent import create_network_agent
        
        # Crear orchestrator y registrar agentes
        orchestrator = AgentOrchestrator()
        
        # Registrar agentes BaseAgent
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            
            security = create_security_agent(temp_path / "security")
            optimization = create_optimization_agent(temp_path / "optimization")
            network = create_network_agent(temp_path / "network")
            
            orchestrator.register_agent(security, auto_start=False)
            orchestrator.register_agent(optimization, auto_start=False)
            orchestrator.register_agent(network, auto_start=False)
        
        # Verificar registro
        registry = get_agent_registry()
        all_agents = registry.get_all_agents()
        
        agent_ids = [a.agent_id for a in all_agents]
        
        # Verificar agentes BaseAgent principales
        assert "security_agent" in agent_ids
        assert "optimization_agent" in agent_ids
        assert "network_agent" in agent_ids
    
    def test_verify_all_systems_returns_complete_data(self):
        """Test que verify_all_systems retorna datos completos."""
        from IMV.core.health import verify_all_systems
        
        result = verify_all_systems()
        
        # Verificar estructura
        assert "suite_version" in result
        assert "score" in result
        assert "status" in result
        assert "timestamp" in result
        assert "components" in result
        assert "summary" in result
        
        # Verificar componentes
        component_names = [c["name"] for c in result["components"]]
        assert "dashboard" in component_names
        assert "agent_system" in component_names
        assert "llm_service" in component_names
    
    def test_orchestrator_can_register_all_agents(self):
        """Test que el orquestador puede registrar todos los agentes."""
        from IMV.core.agents.agent_orchestrator import create_agent_orchestrator
        from IMV.core.agents.security_agent import create_security_agent
        from IMV.core.agents.optimization_agent import create_optimization_agent
        from IMV.core.agents.network_agent import create_network_agent
        
        orchestrator = create_agent_orchestrator()
        
        # Registrar agentes con directorios temporales
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            
            results = {}
            
            # Security Agent
            try:
                security = create_security_agent(temp_path / "security")
                results["security_agent"] = orchestrator.register_agent(security, auto_start=False)
            except Exception as e:
                results["security_agent"] = False
            
            # Optimization Agent
            try:
                optimization = create_optimization_agent(temp_path / "optimization")
                results["optimization_agent"] = orchestrator.register_agent(optimization, auto_start=False)
            except Exception as e:
                results["optimization_agent"] = False
            
            # Network Agent
            try:
                network = create_network_agent(temp_path / "network")
                results["network_agent"] = orchestrator.register_agent(network, auto_start=False)
            except Exception as e:
                results["network_agent"] = False
        
        # Verificar que los agentes BaseAgent se registraron
        assert results.get("security_agent") is True
        assert results.get("optimization_agent") is True
        assert results.get("network_agent") is True
    
    def test_api_v2_endpoints_exist(self):
        """Test que los endpoints v2 existen."""
        try:
            from dashboard.app import app
        except ImportError:
            pytest.skip("Dashboard/Flask no disponible")
        
        client = app.test_client()
        
        # Health v2
        response = client.get('/api/v2/health')
        assert response.status_code == 200
        
        # Agents v2
        response = client.get('/api/v2/agents')
        assert response.status_code == 200
        
        # System info
        response = client.get('/api/v2/system/info')
        assert response.status_code == 200


if __name__ == "__main__":
    print("🔗 Tests Integración - SUITE SOBERANA")
    print("=" * 50)
    pytest.main([__file__, "-v", "--tb=short"])
