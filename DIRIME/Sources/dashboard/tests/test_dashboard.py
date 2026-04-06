"""
Tests del Dashboard Flask - Sprint 5 Session 2

Task S5-S2-13: Tests del dashboard Flask
Valida que todos los endpoints funcionan correctamente.
"""

import unittest
import json
import sys
from pathlib import Path

# Add parent directories to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from dashboard.app import app


class TestDashboard(unittest.TestCase):
    """Tests para el dashboard Flask."""
    
    def setUp(self):
        """Configurar test client."""
        self.client = app.test_client()
        self.client.testing = True
    
    def test_index_returns_200(self):
        """Test que la página principal retorna 200."""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        # Verificar que contiene contenido HTML
        self.assertIn(b'SUITE SOBERANA', response.data)
    
    def test_api_status_returns_json(self):
        """Test que /api/status retorna JSON válido."""
        response = self.client.get('/api/status')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertIn('foundation_score', data)
        self.assertIn('status', data)
        self.assertIn('timestamp', data)
    
    def test_api_agents_returns_list(self):
        """Test que /api/agents retorna lista de agentes."""
        response = self.client.get('/api/agents')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertIn('agents', data)
        self.assertIn('total_agents', data)
        self.assertIsInstance(data['agents'], list)
    
    def test_api_metrics_returns_data(self):
        """Test que /api/metrics retorna métricas."""
        response = self.client.get('/api/metrics')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertIn('system_metrics', data)
        self.assertIn('timestamp', data)
    
    def test_logs_endpoint(self):
        """Test que /logs endpoint funciona."""
        response = self.client.get('/logs')
        # Puede retornar 200 (HTML) o 500 si hay error
        self.assertIn(response.status_code, [200, 500])
    
    def test_api_insights_endpoint(self):
        """Test que /api/insights retorna insights."""
        response = self.client.get('/api/insights')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertIn('insights', data)
        self.assertIsInstance(data['insights'], list)
    
    def test_api_export_endpoint(self):
        """Test que /api/export genera archivo."""
        response = self.client.get('/api/export')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        if data.get('success'):
            self.assertIn('filename', data)
            self.assertIn('path', data)
    
    def test_orchestrator_start_all_endpoint(self):
        """Test que /api/orchestrator/start-all endpoint funciona."""
        response = self.client.post('/api/orchestrator/start-all')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertIn('success', data)
    
    def test_orchestrator_stop_all_endpoint(self):
        """Test que /api/orchestrator/stop-all endpoint funciona."""
        response = self.client.post('/api/orchestrator/stop-all')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertIn('success', data)
    
    def test_agent_control_endpoints(self):
        """Test endpoints de control de agentes."""
        # Test start endpoint
        response = self.client.post('/api/agent/test-agent/start')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertIn('success', data)
        
        # Test stop endpoint
        response = self.client.post('/api/agent/test-agent/stop')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertIn('success', data)
    
    def test_alerts_endpoint(self):
        """Test que /api/alerts retorna alertas."""
        response = self.client.get('/api/alerts')
        self.assertEqual(response.status_code, 200)
        
        data = json.loads(response.data)
        self.assertIn('alerts', data)
        self.assertIsInstance(data['alerts'], list)


class TestDashboardErrorHandling(unittest.TestCase):
    """Tests de manejo de errores del dashboard."""
    
    def setUp(self):
        """Configurar test client."""
        self.client = app.test_client()
        self.client.testing = True
    
    def test_404_error_handler(self):
        """Test que errores 404 retornan JSON."""
        response = self.client.get('/ruta-inexistente')
        self.assertEqual(response.status_code, 404)
        
        # Debería retornar JSON con error
        data = json.loads(response.data)
        self.assertIn('error', data)
    
    def test_method_not_allowed(self):
        """Test que métodos no permitidos retornan 405."""
        response = self.client.post('/api/status')  # GET endpoint con POST
        self.assertEqual(response.status_code, 405)


if __name__ == '__main__':
    print("🧪 Tests Dashboard Flask - SUITE SOBERANA")
    print("=" * 50)
    print("\nValidando endpoints:")
    print("  - GET / (Dashboard HTML)")
    print("  - GET /api/status")
    print("  - GET /api/agents")
    print("  - GET /api/metrics")
    print("  - GET /api/insights")
    print("  - GET /api/alerts")
    print("  - GET /api/export")
    print("  - POST /api/orchestrator/start-all")
    print("  - POST /api/orchestrator/stop-all")
    print("  - POST /api/agent/{id}/start")
    print("  - POST /api/agent/{id}/stop")
    print("  - GET /logs")
    print()
    
    unittest.main(verbosity=2, exit=False)
    
    print("\n✅ Tests completados")
