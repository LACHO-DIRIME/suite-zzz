"""
TESTS/unit/test_quantum_security.py
Unit tests for post-quantum security module
"""

import unittest
from unittest.mock import patch, MagicMock
from datetime import datetime
import base64

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from SECURITY.quantum.quantum_security import (
    AxisQuantumSecurity,
    QuantumAlgorithm,
    KeyType,
    QuantumKeyPair,
    QuantumSignature
)

class TestAxisQuantumSecurity(unittest.TestCase):
    """Test cases for AxisQuantumSecurity class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.quantum = AxisQuantumSecurity()
    
    def test_init(self):
        """Test quantum security initialization"""
        self.assertIsInstance(self.quantum, AxisQuantumSecurity)
        self.assertEqual(len(self.quantum.key_pairs), 0)
        self.assertEqual(len(self.quantum.signatures), 0)
        self.assertTrue(self.quantum.quantum_random_enabled)
    
    def test_get_supported_algorithms(self):
        """Test getting supported algorithms"""
        algorithms = self.quantum.get_supported_algorithms()
        self.assertIsInstance(algorithms, list)
        self.assertGreater(len(algorithms), 0)
        
        # Check that common algorithms are included
        expected_algorithms = [
            "CRYSTALS-Kyber-512",
            "CRYSTALS-Kyber-768", 
            "CRYSTALS-Kyber-1024",
            "CRYSTALS-Dilithium2",
            "CRYSTALS-Dilithium3",
            "CRYSTALS-Dilithium5"
        ]
        
        for algo in expected_algorithms:
            self.assertIn(algo, algorithms)
    
    def test_generate_pq_keypair_invalid_algorithm(self):
        """Test key pair generation with invalid algorithm"""
        result = self.quantum.generate_pq_keypair("INVALID-ALGORITHM")
        
        self.assertIn("error", result)
        self.assertIn("supported_algorithms", result)
        self.assertIn("INVALID-ALGORITHM", result["error"])
    
    def test_generate_pq_keypair_invalid_key_type(self):
        """Test key pair generation with invalid key type"""
        result = self.quantum.generate_pq_keypair(key_type="INVALID-TYPE")
        
        self.assertIn("error", result)
        self.assertIn("supported_algorithms", result)
    
    def test_generate_dilithium_keypair(self):
        """Test Dilithium key pair generation"""
        with patch('SECURITY.quantum.quantum_security.CRYPTOGRAPHY_AVAILABLE', True):
            result = self.quantum.generate_pq_keypair("CRYSTALS-Dilithium3", "signature")
            
            self.assertNotIn("error", result)
            self.assertIn("key_id", result)
            self.assertEqual(result["algorithm"], "CRYSTALS-Dilithium3")
            self.assertEqual(result["key_type"], "signature")
            self.assertIn("public_key", result)
            self.assertIn("private_key", result)
            self.assertIn("created_at", result)
            self.assertIn("security_level", result)
    
    def test_generate_kyber_keypair_stub(self):
        """Test Kyber key pair generation (stub implementation)"""
        result = self.quantum.generate_pq_keypair("CRYSTALS-Kyber-768", "encryption")
        
        # Should return NotImplementedError for pqcrypto dependency
        self.assertIn("error", result)
        self.assertIn("PENDIENTE: requiere pip install pqcrypto", result["error"])
    
    def test_generate_falcon_keypair_stub(self):
        """Test FALCON key pair generation (stub implementation)"""
        result = self.quantum.generate_pq_keypair("FALCON-512", "signature")
        
        # Should return NotImplementedError for pqcrypto dependency
        self.assertIn("error", result)
        self.assertIn("PENDIENTE: requiere pip install pqcrypto", result["error"])
    
    def test_generate_sphincs_keypair_stub(self):
        """Test SPHINCS+ key pair generation (stub implementation)"""
        result = self.quantum.generate_pq_keypair("SPHINCS+-SHAKE128", "signature")
        
        # Should return NotImplementedError for pqcrypto dependency
        self.assertIn("error", result)
        self.assertIn("PENDIENTE: requiere pip install pqcrypto", result["error"])
    
    @patch('SECURITY.quantum.quantum_security.CRYPTOGRAPHY_AVAILABLE', True)
    def test_sign_pq_dilithium(self):
        """Test post-quantum signing with Dilithium"""
        # Generate key pair first
        key_result = self.quantum.generate_pq_keypair("CRYSTALS-Dilithium3", "signature")
        key_id = key_result["key_id"]
        
        # Test signing
        test_data = b"test message for signing"
        signature = self.quantum.sign_pq(test_data, "CRYSTALS-Dilithium3", key_id=key_id)
        
        self.assertIsInstance(signature, bytes)
        self.assertGreater(len(signature), 0)
        
        # Verify signature
        is_valid = self.quantum.verify_pq(signature, test_data, "CRYSTALS-Dilithium3", key_id=key_id)
        self.assertTrue(is_valid)
    
    @patch('SECURITY.quantum.quantum_security.CRYPTOGRAPHY_AVAILABLE', True)
    def test_verify_pq_invalid_signature(self):
        """Test verification with invalid signature"""
        # Generate key pair first
        key_result = self.quantum.generate_pq_keypair("CRYSTALS-Dilithium3", "signature")
        key_id = key_result["key_id"]
        
        # Test with invalid signature
        test_data = b"test message"
        invalid_signature = b"invalid_signature"
        
        is_valid = self.quantum.verify_pq(invalid_signature, test_data, "CRYSTALS-Dilithium3", key_id=key_id)
        self.assertFalse(is_valid)
    
    def test_sign_falcon_stub(self):
        """Test FALCON signing (stub implementation)"""
        test_data = b"test message"
        
        with self.assertRaises(NotImplementedError) as context:
            self.quantum.sign_pq(test_data, "FALCON-512")
        
        self.assertIn("PENDIENTE: requiere pip install pqcrypto", str(context.exception))
    
    def test_sign_sphincs_stub(self):
        """Test SPHINCS+ signing (stub implementation)"""
        test_data = b"test message"
        
        with self.assertRaises(NotImplementedError) as context:
            self.quantum.sign_pq(test_data, "SPHINCS+-SHAKE128")
        
        self.assertIn("PENDIENTE: requiere pip install pqcrypto", str(context.exception))
    
    def test_get_quantum_random_bytes(self):
        """Test quantum random bytes generation"""
        random_bytes = self.quantum.get_quantum_random_bytes(32)
        
        self.assertIsInstance(random_bytes, bytes)
        self.assertEqual(len(random_bytes), 32)
        
        # Test different lengths
        for length in [16, 24, 32, 64]:
            random_bytes = self.quantum.get_quantum_random_bytes(length)
            self.assertEqual(len(random_bytes), length)
    
    def test_get_key_info(self):
        """Test getting key information"""
        # Non-existent key
        key_info = self.quantum.get_key_info("non_existent")
        self.assertIsNone(key_info)
        
        # Generate key and get info
        with patch('SECURITY.quantum.quantum_security.CRYPTOGRAPHY_AVAILABLE', True):
            key_result = self.quantum.generate_pq_keypair("CRYSTALS-Dilithium3", "signature")
            key_id = key_result["key_id"]
            
            key_info = self.quantum.get_key_info(key_id)
            self.assertIsNotNone(key_info)
            self.assertEqual(key_info["key_id"], key_id)
            self.assertEqual(key_info["algorithm"], "CRYSTALS-Dilithium3")
            self.assertEqual(key_info["key_type"], "signature")
    
    def test_list_keys(self):
        """Test listing all keys"""
        # Initially empty
        keys = self.quantum.list_keys()
        self.assertEqual(len(keys), 0)
        
        # Generate keys and list
        with patch('SECURITY.quantum.quantum_security.CRYPTOGRAPHY_AVAILABLE', True):
            # Use only algorithms that work with fallback implementation
            key1 = self.quantum.generate_pq_keypair("CRYSTALS-Dilithium3", "signature")
            key2 = self.quantum.generate_pq_keypair("CRYSTALS-Dilithium2", "signature")
            
            # Verify both keys were generated successfully
            self.assertNotIn("error", key1)
            self.assertNotIn("error", key2)
            
            keys = self.quantum.list_keys()
            self.assertEqual(len(keys), 2)
    
    def test_delete_key(self):
        """Test deleting keys"""
        # Generate key first
        with patch('SECURITY.quantum.quantum_security.CRYPTOGRAPHY_AVAILABLE', True):
            key_result = self.quantum.generate_pq_keypair("CRYSTALS-Dilithium3", "signature")
            key_id = key_result["key_id"]
            
            # Delete existing key
            deleted = self.quantum.delete_key(key_id)
            self.assertTrue(deleted)
            
            # Try to delete non-existent key
            deleted = self.quantum.delete_key("non_existent")
            self.assertFalse(deleted)
            
            # Verify key is gone
            key_info = self.quantum.get_key_info(key_id)
            self.assertIsNone(key_info)
    
    def test_rotate_key(self):
        """Test key rotation"""
        # Generate key first
        with patch('SECURITY.quantum.quantum_security.CRYPTOGRAPHY_AVAILABLE', True):
            key_result = self.quantum.generate_pq_keypair("CRYSTALS-Dilithium3", "signature")
            old_key_id = key_result["key_id"]
            
            # Rotate key
            rotation_result = self.quantum.rotate_key(old_key_id)
            
            self.assertNotIn("error", rotation_result)
            self.assertEqual(rotation_result["old_key_id"], old_key_id)
            self.assertIn("new_key_id", rotation_result)
            self.assertIn("rotated_at", rotation_result)
            
            # Verify old key is deleted
            old_key_info = self.quantum.get_key_info(old_key_id)
            self.assertIsNone(old_key_info)
            
            # Verify new key exists
            new_key_id = rotation_result["new_key_id"]
            new_key_info = self.quantum.get_key_info(new_key_id)
            self.assertIsNotNone(new_key_info)
    
    def test_rotate_nonexistent_key(self):
        """Test rotating non-existent key"""
        rotation_result = self.quantum.rotate_key("non_existent")
        self.assertIsNone(rotation_result)
    
    def test_set_security_policy(self):
        """Test setting security policies"""
        # Set a policy
        self.quantum.set_security_policy("test_policy", "test_value")
        self.assertEqual(self.quantum.security_policies["test_policy"], "test_value")
        
        # Override existing policy
        self.quantum.set_security_policy("quantum_resistance_required", True)
        self.assertTrue(self.quantum.security_policies["quantum_resistance_required"])
    
    def test_security_policies_initialization(self):
        """Test security policies are properly initialized"""
        expected_policies = [
            "minimum_key_size",
            "quantum_resistance_required",
            "hybrid_mode",
            "signature_algorithm",
            "encryption_algorithm",
            "key_rotation_interval",
            "quantum_random_enabled",
            "fallback_to_classical"
        ]
        
        for policy in expected_policies:
            self.assertIn(policy, self.quantum.security_policies)


class TestQuantumAlgorithm(unittest.TestCase):
    """Test cases for QuantumAlgorithm enum"""
    
    def test_algorithm_values(self):
        """Test algorithm enum values"""
        expected_algorithms = [
            "CRYSTALS-Kyber-512",
            "CRYSTALS-Kyber-768",
            "CRYSTALS-Kyber-1024",
            "CRYSTALS-Dilithium2",
            "CRYSTALS-Dilithium3",
            "CRYSTALS-Dilithium5",
            "FALCON-512",
            "FALCON-1024",
            "SPHINCS+-SHAKE128",
            "SPHINCS+-SHAKE256"
        ]
        
        for algo_str in expected_algorithms:
            algo = QuantumAlgorithm(algo_str)
            self.assertEqual(algo.value, algo_str)


class TestKeyType(unittest.TestCase):
    """Test cases for KeyType enum"""
    
    def test_key_type_values(self):
        """Test key type enum values"""
        expected_types = ["encryption", "signature", "key_exchange"]
        
        for type_str in expected_types:
            key_type = KeyType(type_str)
            self.assertEqual(key_type.value, type_str)


if __name__ == '__main__':
    unittest.main()
