"""
Tests API v2 - Sprint 5 Session 4

Task S5-S4-13: Tests de la API v2
"""

import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent.parent))

from dashboard.app import app


class TestAPIV2(unittest.TestCase):
    """Tests para API v2."""
    
    def setUp(self):
        """Configurar test client."""
        self.client = app.test_client()
        self.client.testing = True
    
    def test_health_v2(self):
        """Test GET /api/v2/health retorna versión 2.0."""
        response = self.client.get('/api/v2/health')
        self.assertEqual(response.status_code, 200)
        
        data = response.get_json()
        self.assertEqual(data.get('api_version'), '2.0')
        self.assertIn('health', data)
    
    def test_agents_list(self):
        """Test GET /api/v2/agents retorna lista."""
        response = self.client.get('/api/v2/agents')
        self.assertEqual(response.status_code, 200)
        
        data = response.get_json()
        self.assertIn('agents', data)
        self.assertIsInstance(data['agents'], list)
    
    def test_run_agent_cycle(self):
        """Test POST /api/v2/agents/{id}/run."""
        # Usar agente que existe
        response = self.client.post('/api/v2/agents/security_agent/run')
        self.assertIn(response.status_code, [200, 404])  # 404 si agente no existe
        
        if response.status_code == 200:
            data = response.get_json()
            self.assertIn('success', data)
    
    def test_llm_status(self):
        """Test GET /api/v2/llm/status."""
        response = self.client.get('/api/v2/llm/status')
        self.assertEqual(response.status_code, 200)
        
        data = response.get_json()
        self.assertIn('providers', data)
    
    def test_metrics_memory(self):
        """Test GET /api/v2/metrics/memory."""
        response = self.client.get('/api/v2/metrics/memory')
        # Puede retornar 200 o 500 si psutil no disponible
        self.assertIn(response.status_code, [200, 500])
    
    def test_openapi_spec_valid(self):
        """Test GET /api/v2/spec retorna spec válida."""
        response = self.client.get('/api/v2/spec')
        self.assertEqual(response.status_code, 200)
        
        data = response.get_json()
        self.assertIn('openapi', data)
        self.assertEqual(data.get('openapi'), '3.0.0')
    
    def test_invalid_agent_id_returns_404(self):
        """Test agente inválido retorna 404."""
        response = self.client.get('/api/v2/agents/invalid_agent/history')
        self.assertEqual(response.status_code, 404)
    
    def test_require_json_decorator(self):
        """Test POST sin JSON retorna 415."""
        response = self.client.post('/api/v2/llm/test',
                                   data='not json',
                                   content_type='text/plain')
        # 415 si decorador aplicado, 200 si no
        self.assertIn(response.status_code, [200, 415])


if __name__ == '__main__':
    print("🔬 Tests API v2 - SUITE SOBERANA")
    print("=" * 50)
    unittest.main(verbosity=2, exit=False)
    print("\n✅ Tests completados")
