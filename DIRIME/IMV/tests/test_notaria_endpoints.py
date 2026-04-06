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

if __name__ == "__main__":
    unittest.main()
