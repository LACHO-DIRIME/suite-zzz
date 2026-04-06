# test_crypto_seats.py — Tests unitarios para CRYPTO_ASIENTOS
# Session 1 Sprint 4 - Tests básicos LOW_RAM

import unittest
import gc
import sys
from pathlib import Path

# Agregar path para importar módulos IMV
sys.path.insert(0, str(Path(__file__).parent.parent))

from IMV.core.crypto_seats import (
    HeadSeat, KeySeat, LinkSeat, SealOfSecrecy,
    CryptoSeatsRegistry, SeatStatus, HeadSeatStatus
)


class TestHeadSeat(unittest.TestCase):
    """Tests para HeadSeat - autoridad de dirección."""
    
    def setUp(self):
        """Setup para cada test."""
        self.head_seat = HeadSeat()
        gc.collect()  # LOW_RAM: limpiar antes de cada test
    
    def test_head_seat_initialize(self):
        """Test inicialización de HeadSeat con secreto."""
        secret = b"test_secret_123"
        result = self.head_seat.initialize(secret)
        
        self.assertTrue(result)
        self.assertEqual(self.head_seat.status, HeadSeatStatus.HEAD_ACTIVE)
        self.assertIsNotNone(self.head_seat.master_hash)
        self.assertEqual(len(self.head_seat.master_hash), 64)  # SHA3-256 hex
        
    def test_head_seat_initialize_empty_secret(self):
        """Test inicialización con secreto vacío."""
        result = self.head_seat.initialize(b"")
        
        self.assertTrue(result)  # Debería funcionar incluso con secreto vacío
        self.assertEqual(self.head_seat.status, HeadSeatStatus.HEAD_ACTIVE)
        
    def test_declare_vector(self):
        """Test declaración de vector de dirección."""
        # Primero inicializar
        self.head_seat.initialize(b"test")
        
        # Declarar vector
        result = self.head_seat.declare_vector(
            priority="high_priority",
            destino="target_module",
            velocidad="fast"
        )
        
        self.assertTrue(result)
        self.assertEqual(self.head_seat.vector_priority, "high_priority")
        self.assertEqual(self.head_seat.vector_destino, "target_module")
        self.assertEqual(self.head_seat.vector_velocidad, "fast")
        self.assertIsNotNone(self.head_seat.vector_integridad)
        
    def test_declare_vector_without_initialization(self):
        """Test declaración de vector sin inicialización."""
        result = self.head_seat.declare_vector("high", "target", "fast")
        
        self.assertFalse(result)  # Debería fallar sin inicialización
        
    def test_integrity_verification(self):
        """Test verificación de integridad."""
        self.head_seat.initialize(b"test")
        
        # Verificar integridad
        is_valid = self.head_seat.verify_integrity()
        self.assertTrue(is_valid)
        
        # Modificar estado y verificar cambio en hash
        original_hash = self.head_seat.integrity_hash
        self.head_seat.last_activity = 999999999.0
        self.head_seat._update_integrity()
        
        self.assertNotEqual(self.head_seat.integrity_hash, original_hash)


class TestKeySeat(unittest.TestCase):
    """Tests para KeySeat - autoridad de identidad."""
    
    def setUp(self):
        """Setup para cada test."""
        self.key_seat = KeySeat()
        self.key_seat.activate()  # Activar para poder derivar claves
        gc.collect()
    
    def test_key_seat_derive_key(self):
        """Test derivación de claves para propósito específico."""
        purpose = "notaria"
        derived_key = self.key_seat.derive_key(purpose)
        
        self.assertIsInstance(derived_key, bytes)
        self.assertEqual(len(derived_key), 32)  # HMAC-SHA256 = 32 bytes
        
    def test_derive_key_different_purposes(self):
        """Test que diferentes propósitos generan claves diferentes."""
        key1 = self.key_seat.derive_key("notaria")
        key2 = self.key_seat.derive_key("chat")
        
        self.assertNotEqual(key1, key2)
        self.assertEqual(len(key1), 32)
        self.assertEqual(len(key2), 32)
        
    def test_derive_key_same_purpose_same_key(self):
        """Test que mismo propósito genera misma clave."""
        key1 = self.key_seat.derive_key("notaria")
        key2 = self.key_seat.derive_key("notaria")
        
        self.assertEqual(key1, key2)
        
    def test_derive_key_inactive_seat(self):
        """Test derivación con asiento inactivo."""
        self.key_seat.deactivate()
        
        derived_key = self.key_seat.derive_key("notaria")
        self.assertEqual(derived_key, b"")  # Debería retornar vacío


class TestLinkSeat(unittest.TestCase):
    """Tests para LinkSeat - autoridad de enlaces."""
    
    def setUp(self):
        """Setup para cada test."""
        self.link_seat = LinkSeat()
        self.link_seat.activate()
        gc.collect()
    
    def test_create_link(self):
        """Test creación de enlace entre asientos."""
        source = "head_seat"
        target = "key_seat"
        
        token = self.link_seat.create_link(source, target)
        
        self.assertIsInstance(token, str)
        self.assertEqual(len(token), 64)  # SHA256 hex
        self.assertIn(token, self.link_seat.active_connections)
        
    def test_create_link_different_sources(self):
        """Test que diferentes fuentes generan tokens diferentes."""
        token1 = self.link_seat.create_link("head", "key")
        token2 = self.link_seat.create_link("shield", "flow")
        
        self.assertNotEqual(token1, token2)
        
    def test_create_link_inactive_seat(self):
        """Test creación con asiento inactivo."""
        self.link_seat.deactivate()
        
        token = self.link_seat.create_link("head", "key")
        self.assertEqual(token, "")  # Debería retornar vacío


class TestSealOfSecrecy(unittest.TestCase):
    """Tests para SealOfSecrecy - sello de sesión."""
    
    def setUp(self):
        """Setup para cada test."""
        self.seal = SealOfSecrecy()
        self.seal.activate()
        gc.collect()
    
    def test_seal_session(self):
        """Test creación de sello para sesión."""
        session_id = "session_123"
        
        seal_record = self.seal.seal(session_id)
        
        self.assertIsInstance(seal_record, dict)
        self.assertIn("seal", seal_record)
        self.assertIn("timestamp", seal_record)
        self.assertIn("session_id", seal_record)
        self.assertEqual(seal_record["session_id"], session_id)
        self.assertIsInstance(seal_record["timestamp"], int)
        self.assertEqual(len(seal_record["seal"]), 64)  # HMAC-SHA256 hex
        
    def test_seal_different_sessions(self):
        """Test que diferentes sesiones generan sellos diferentes."""
        seal1 = self.seal.seal("session1")
        seal2 = self.seal.seal("session2")
        
        self.assertNotEqual(seal1["seal"], seal2["seal"])
        
    def test_seal_inactive(self):
        """Test sello con asiento inactivo."""
        self.seal.deactivate()
        
        seal_record = self.seal.seal("session123")
        
        self.assertEqual(seal_record["seal"], "")
        self.assertEqual(seal_record["timestamp"], 0)
        self.assertIn("error", seal_record)


class TestCryptoSeatsRegistry(unittest.TestCase):
    """Tests para CryptoSeatsRegistry - registro central."""
    
    def setUp(self):
        """Setup para cada test."""
        self.registry = CryptoSeatsRegistry()
        gc.collect()
    
    def test_singleton_pattern(self):
        """Test que registry es singleton."""
        registry1 = CryptoSeatsRegistry.get()
        registry2 = CryptoSeatsRegistry.get()
        
        self.assertIs(registry1, registry2)
        
    def test_initialization(self):
        """Test inicialización del registro."""
        report = self.registry.status_report()
        
        self.assertEqual(report["total_seats"], 8)
        self.assertGreaterEqual(report["active_seats"], 0)  # Puede variar según inicialización
        self.assertEqual(len(report["seats"]), 8)
        
        # Verificar que todos los asientos esperados existen
        expected_seats = [
            "head_seat", "key_seat", "link_seat", "seal_of_secrecy",
            "shield_seat", "spark_seat", "flow_seat", "way_agnostic_seat"
        ]
        for seat_id in expected_seats:
            self.assertIn(seat_id, report["seats"])
            
    def test_get_seat(self):
        """Test obtención de asiento específico."""
        head_seat = self.registry.get_seat("head_seat")
        
        self.assertIsNotNone(head_seat)
        self.assertEqual(head_seat.seat_id, "head_seat")
        
        # Test asiento inexistente
        non_existent = self.registry.get_seat("non_existent_seat")
        self.assertIsNone(non_existent)
        
    def test_register_custom_seat(self):
        """Test registro de asiento personalizado."""
        from IMV.core.crypto_seats import CryptoSeat
        
        custom_seat = CryptoSeat("custom_seat", "custom")
        self.registry.register(custom_seat)
        
        retrieved = self.registry.get_seat("custom_seat")
        self.assertIs(retrieved, custom_seat)
        
    def test_activate_all(self):
        """Test activación de todos los asientos."""
        results = self.registry.activate_all()
        
        self.assertEqual(len(results), 8)
        # Todos deberían poder activarse
        for seat_id, result in results.items():
            self.assertTrue(result, f"Failed to activate {seat_id}")
            
        # Verificar reporte actualizado
        report = self.registry.status_report()
        self.assertEqual(report["active_seats"], 8)
        
    def test_status_report_structure(self):
        """Test estructura del reporte de estado."""
        report = self.registry.status_report()
        
        required_keys = ["registry_status", "total_seats", "active_seats", 
                         "compromised_seats", "seats"]
        for key in required_keys:
            self.assertIn(key, report)
            
        # Verificar estructura de cada asiento
        for seat_id, seat_report in report["seats"].items():
            self.assertIn("seat_id", seat_report)
            self.assertIn("seat_type", seat_report)
            self.assertIn("status", seat_report)
            self.assertIn("integrity_valid", seat_report)


class TestLowRAMConstraints(unittest.TestCase):
    """Tests para verificar restricciones LOW_RAM."""
    
    def test_memory_usage_basic(self):
        """Test uso de memoria básico."""
        initial_objects = len(gc.get_objects())
        
        # Crear y usar asientos
        head = HeadSeat()
        head.initialize(b"test")
        
        key = KeySeat()
        key.activate()
        key.derive_key("test")
        
        registry = CryptoSeatsRegistry.get()
        registry.activate_all()
        
        final_objects = len(gc.get_objects())
        objects_created = final_objects - initial_objects
        
        # LOW_RAM: debería crear menos de 1000 objetos para operaciones básicas
        self.assertLess(objects_created, 1000, 
                       f"Too many objects created: {objects_created}")
        
    def test_gc_after_operations(self):
        """Test que gc.collect() funciona después de operaciones."""
        # Realizar operaciones
        registry = CryptoSeatsRegistry.get()
        registry.activate_all()
        
        # Forzar garbage collection
        objects_before = len(gc.get_objects())
        gc.collect()
        objects_after = len(gc.get_objects())
        
        # Debería reducir el número de objetos
        self.assertLessEqual(objects_after, objects_before)


if __name__ == "__main__":
    # Ejecutar tests con verbose output
    unittest.main(verbosity=2)
