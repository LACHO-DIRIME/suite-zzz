"""
Tests para NetworkAgent - Sprint 5 Session 5

Task S5-S5-04: Tests unitarios para NetworkAgent
"""

import pytest
import tempfile
import shutil
from pathlib import Path
from unittest.mock import patch, MagicMock

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from IMV.core.agents.network_agent import NetworkAgent, create_network_agent


class TestNetworkAgent:
    """Tests para NetworkAgent."""
    
    def setup_method(self):
        """Setup para cada test."""
        self.temp_dir = tempfile.mkdtemp()
        self.db_dir = Path(self.temp_dir)
    
    def teardown_method(self):
        """Cleanup después de cada test."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_network_agent_initialization(self):
        """Test inicialización de NetworkAgent."""
        agent = create_network_agent(self.db_dir)
        
        assert agent.agent_id == "network_agent"
        assert agent.db_dir == self.db_dir
    
    def test_database_creation(self):
        """Test que se crean las tablas en SQLite."""
        agent = create_network_agent(self.db_dir)
        
        # Verificar que la DB existe
        expected_db_path = self.db_dir / "network_agent.db"
        assert expected_db_path.exists()
    
    def test_gather_context_structure(self):
        """Test que _gather_context retorna estructura correcta."""
        agent = create_network_agent(self.db_dir)
        
        # Mockear requests para evitar llamadas reales
        with patch('requests.get') as mock_get:
            mock_response = MagicMock()
            mock_response.status_code = 200
            mock_get.return_value = mock_response
            
            context = agent._gather_context()
            
            # Verificar estructura
            assert isinstance(context, dict)
            assert "groq" in context or "openrouter" in context or "huggingface" in context
    
    def test_analyze_with_all_up(self):
        """Test analyze cuando todos los providers están up."""
        agent = create_network_agent(self.db_dir)
        
        context = {
            "groq": {"up": True, "latency_ms": 100, "status_code": 200},
            "openrouter": {"up": True, "latency_ms": 150, "status_code": 200}
        }
        
        analysis = agent.analyze(context)
        
        assert analysis["status"] == "all_up"
        assert analysis["down_count"] == 0
        assert "providers" in analysis
    
    def test_analyze_with_down_providers(self):
        """Test analyze cuando hay providers caídos."""
        agent = create_network_agent(self.db_dir)
        
        context = {
            "groq": {"up": False, "error": "timeout"},
            "openrouter": {"up": True, "latency_ms": 150}
        }
        
        analysis = agent.analyze(context)
        
        assert analysis["status"] == "degraded"
        assert analysis["down_count"] == 1
        assert "groq" in analysis["down_providers"]
    
    def test_act_with_alert_action(self):
        """Test act con acción de alerta."""
        agent = create_network_agent(self.db_dir)
        
        analysis = {
            "action": "alert",
            "down_providers": ["groq"]
        }
        
        result = agent.act(analysis)
        
        assert result["action_type"] == "alert"
        assert result["executed"] is True
    
    def test_act_with_switch_action(self):
        """Test act con acción de cambio de provider."""
        agent = create_network_agent(self.db_dir)
        
        analysis = {
            "action": "switch_to",
            "target_provider": "openrouter"
        }
        
        result = agent.act(analysis)
        
        assert result["action_type"] == "switch_to"
        assert result["executed"] is True
    
    def test_run_cycle(self):
        """Test ciclo completo del agente."""
        agent = create_network_agent(self.db_dir)
        
        with patch('requests.get') as mock_get:
            mock_response = MagicMock()
            mock_response.status_code = 200
            mock_get.return_value = mock_response
            
            result = agent.run_cycle()
            
            assert "success" in result
            assert "cycle" in result
            assert result["cycle"] == 1
    
    def test_get_latest_status_empty(self):
        """Test get_latest_status cuando no hay datos."""
        agent = create_network_agent(self.db_dir)
        
        # Con DB vacía
        status = agent.get_latest_status()
        
        assert "latest" in status
        assert "total_checks" in status


def test_create_network_agent_factory():
    """Test factory function create_network_agent."""
    with tempfile.TemporaryDirectory() as temp_dir:
        agent = create_network_agent(Path(temp_dir))
        
        assert isinstance(agent, NetworkAgent)
        assert agent.agent_id == "network_agent"


if __name__ == "__main__":
    print("🧪 Tests NetworkAgent - SUITE SOBERANA")
    print("=" * 50)
    pytest.main([__file__, "-v", "--tb=short"])
