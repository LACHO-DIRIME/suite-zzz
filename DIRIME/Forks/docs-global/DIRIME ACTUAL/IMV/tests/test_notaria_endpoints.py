import unittest
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

class TestNotariaEndpoints(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        try:
            from fastapi.testclient import TestClient
            from IMV.api.app import app
            cls.client = TestClient(app)
            cls.available = True
        except ImportError:
            cls.available = False

    def setUp(self):
        if not self.available:
            self.skipTest("fastapi/TestClient no disponible")

    def test_health_endpoint(self):
        r = self.client.get("/health")
        self.assertEqual(r.status_code, 200)
        data = r.json()
        self.assertIn("status", data)
        self.assertEqual(data["status"], "ok")

    def test_certifica_basic(self):
        r = self.client.post("/api/notaria/certifica", json={
            "contenido": "documento de prueba",
            "tipo": "TEST",
            "autor": "test_suite"
        })
        self.assertEqual(r.status_code, 200)
        data = r.json()
        self.assertIn("doc_id", data)
        self.assertIn("hash", data)
        self.assertEqual(data["status"], "CERTIFICADO")
        # Allow both CERT- and mock mode IDs
        self.assertTrue(data["doc_id"].startswith("CERT-") or data.get("mode") == "mock")

    def test_certifica_genera_hash_sha256(self):
        r = self.client.post("/api/notaria/certifica", json={"contenido": "abc"})
        self.assertEqual(len(r.json()["hash"]), 64)  # SHA256 = 64 hex chars

    def test_sella_doc_existente(self):
        # Primero certifica
        r1 = self.client.post("/api/notaria/certifica", json={"contenido": "para sellar"})
        doc_id = r1.json()["doc_id"]
        # Luego sella
        r2 = self.client.post("/api/notaria/sella", json={"doc_id": doc_id, "metadata": {"firmado": True}})
        self.assertEqual(r2.status_code, 200)
        self.assertEqual(r2.json()["status"], "SELLADO")

    def test_sella_doc_inexistente_retorna_404(self):
        r = self.client.post("/api/notaria/sella", json={"doc_id": "NO-EXISTE-999"})
        self.assertEqual(r.status_code, 404)

    def test_inmutabiliza_flujo_completo(self):
        r1 = self.client.post("/api/notaria/certifica", json={"contenido": "para inmutabilizar"})
        doc_id = r1.json()["doc_id"]
        r2 = self.client.post("/api/notaria/inmutabiliza", json={"doc_id": doc_id, "razon": "cierre legal"})
        self.assertEqual(r2.status_code, 200)
        self.assertTrue(r2.json()["ledger_sealed"])

    def test_status_retorna_historial(self):
        r1 = self.client.post("/api/notaria/certifica", json={"contenido": "historial test"})
        doc_id = r1.json()["doc_id"]
        r2 = self.client.get(f"/api/notaria/status/{doc_id}")
        self.assertEqual(r2.status_code, 200)
        data = r2.json()
        self.assertIn("eventos", data)
        self.assertGreater(len(data["eventos"]), 0)

    def test_scalar_s_retorna_metrica(self):
        r = self.client.get("/api/notaria/scalar-s")
        self.assertEqual(r.status_code, 200)
        data = r.json()
        self.assertIn("s", data)
        self.assertIsInstance(data["s"], (int, float))
        self.assertGreaterEqual(data["s"], 0)
        self.assertLessEqual(data["s"], 100)

    def test_archivo_endpoint_retorna_estado_completo(self):
        """Test del endpoint /archivo con scalar_s real y métricas del sistema."""
        r = self.client.get("/api/notaria/archivo")
        self.assertEqual(r.status_code, 200)
        data = r.json()
        
        # Verificar estructura básica
        self.assertIn("scalar_s", data)
        self.assertIn("status", data)
        self.assertIn("source", data)
        self.assertIn("documentos_certificados", data)
        self.assertIn("tx_total", data)
        self.assertIn("timestamp", data)
        self.assertIn("sistema", data)
        self.assertIn("version", data)
        
        # Verificar valores
        self.assertIsInstance(data["scalar_s"], (int, float))
        self.assertEqual(data["sistema"], "10197210DRM")
        self.assertEqual(data["version"], "0.5.0")
        self.assertIsInstance(data["documentos_certificados"], int)
        self.assertIsInstance(data["tx_total"], int)
        self.assertGreaterEqual(data["documentos_certificados"], 0)
        self.assertGreaterEqual(data["tx_total"], 0)
        
        # Verificar components (opcional)
        if "components" in data:
            self.assertIsInstance(data["components"], dict)

    def test_export_retorna_reporte_completo(self):
        r = self.client.get("/api/notaria/export")
        self.assertEqual(r.status_code, 200)
        data = r.json()
        self.assertIn("report_timestamp", data)
        self.assertIn("scalar_s", data)
        self.assertIn("total_transactions", data)
        self.assertIn("transactions", data)
        self.assertIsInstance(data["transactions"], list)
        self.assertIsInstance(data["scalar_s"], (int, float))

    def test_health_deep_retorna_estado(self):
        r = self.client.get("/api/notaria/health/deep")
        self.assertEqual(r.status_code, 200)
        data = r.json()
        self.assertIn("status", data)
        self.assertIn("db_connected", data)
        self.assertIn("scalar_s", data)
        self.assertIn("routes_registered", data)

if __name__ == "__main__":
    unittest.main()
