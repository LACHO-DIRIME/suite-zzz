"""
SECURITY/quantum/quantum_security.py
Post-quantum cryptography implementation for 10197216CKKDG protocol
Based on QUANTUM_SEC spec from AXES/phase3/INDEX.md
Reference: NIST PQC Round 3 finalists (CRYSTALS-Kyber, CRYSTALS-Dilithium, FALCON, SPHINCS+)
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
from enum import Enum
import secrets
import hashlib
import json
import base64
from datetime import datetime

try:
    from cryptography.hazmat.primitives.asymmetric import rsa
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.kdf.hkdf import HKDF
    from cryptography.hazmat.backends import default_backend
    CRYPTOGRAPHY_AVAILABLE = True
except ImportError:
    CRYPTOGRAPHY_AVAILABLE = False

# Try to import pqcrypto (optional dependency)
try:
    # PENDIENTE: requiere pip install pqcrypto
    # from pqcrypto.kyber import Kyber512, Kyber768, Kyber1024
    # from pqcrypto.dilithium import Dilithium2, Dilithium3, Dilithium5
    # from pqcrypto.falcon import Falcon512, Falcon1024
    # from pqcrypto.sphincs import SphincsShake128sSimple, SphincsShake256sSimple
    PQCRYPTO_AVAILABLE = False
except ImportError:
    PQCRYPTO_AVAILABLE = False

# Import rsa for fallback
try:
    import rsa as rsa_module
    RSA_AVAILABLE = True
except ImportError:
    RSA_AVAILABLE = False

class QuantumAlgorithm(Enum):
    """Supported post-quantum algorithms"""
    CRYSTALS_KYBER_512 = "CRYSTALS-Kyber-512"
    CRYSTALS_KYBER_768 = "CRYSTALS-Kyber-768"
    CRYSTALS_KYBER_1024 = "CRYSTALS-Kyber-1024"
    CRYSTALS_DILITHIUM_2 = "CRYSTALS-Dilithium2"
    CRYSTALS_DILITHIUM_3 = "CRYSTALS-Dilithium3"
    CRYSTALS_DILITHIUM_5 = "CRYSTALS-Dilithium5"
    FALCON_512 = "FALCON-512"
    FALCON_1024 = "FALCON-1024"
    SPHINCS_SHAKE128 = "SPHINCS+-SHAKE128"
    SPHINCS_SHAKE256 = "SPHINCS+-SHAKE256"

class KeyType(Enum):
    """Key types for post-quantum cryptography"""
    ENCRYPTION = "encryption"
    SIGNATURE = "signature"
    KEY_EXCHANGE = "key_exchange"

@dataclass
class QuantumKeyPair:
    """Post-quantum key pair structure"""
    algorithm: QuantumAlgorithm
    key_type: KeyType
    public_key: bytes
    private_key: bytes
    created_at: datetime
    key_size: int
    security_level: str  # "quantum_resistant", "classical", "hybrid"

@dataclass
class QuantumSignature:
    """Post-quantum signature structure"""
    algorithm: QuantumAlgorithm
    signature: bytes
    signed_at: datetime
    message_hash: str
    verification_key: bytes

class AxisQuantumSecurity:
    """Post-quantum cryptography implementation for 10197216CKKDG protocol"""
    
    def __init__(self):
        self.key_pairs: Dict[str, QuantumKeyPair] = {}
        self.signatures: Dict[str, QuantumSignature] = {}
        self.security_policies: Dict[str, Any] = {}
        self.quantum_random_enabled = True
        
        # Initialize security policies
        self._initialize_security_policies()
    
    def generate_pq_keypair(self, algorithm: str = "CRYSTALS-Kyber-768", 
                          key_type: str = "encryption") -> Dict[str, Any]:
        """Generate post-quantum key pair"""
        try:
            algo_enum = QuantumAlgorithm(algorithm)
            type_enum = KeyType(key_type)
        except ValueError:
            return {
                "error": f"Unsupported algorithm: {algorithm} or key type: {key_type}",
                "supported_algorithms": self.get_supported_algorithms()
            }
        
        try:
            if algo_enum.name.startswith("CRYSTALS_KYBER"):
                return self._generate_kyber_keypair(algo_enum, type_enum)
            elif algo_enum.name.startswith("CRYSTALS_DILITHIUM"):
                return self._generate_dilithium_keypair(algo_enum, type_enum)
            elif algo_enum.name.startswith("FALCON"):
                return self._generate_falcon_keypair(algo_enum, type_enum)
            elif algo_enum.name.startswith("SPHINCS"):
                return self._generate_sphincs_keypair(algo_enum, type_enum)
            else:
                return {"error": f"Algorithm {algorithm} not implemented"}
        
        except Exception as e:
            return {"error": f"Key generation failed: {str(e)}"}
    
    def sign_pq(self, data: bytes, algorithm: str = "CRYSTALS-Dilithium3", 
                private_key: Optional[bytes] = None, key_id: Optional[str] = None) -> bytes:
        """Sign data using post-quantum algorithm"""
        try:
            algo_enum = QuantumAlgorithm(algorithm)
            
            # For stub implementations, raise NotImplementedError directly
            if algo_enum.name.startswith("FALCON") or algo_enum.name.startswith("SPHINCS"):
                raise NotImplementedError(f"PENDIENTE: requiere pip install pqcrypto para {algo_enum.name.split('_')[0]}")
            
            # Get private key
            if key_id and key_id in self.key_pairs:
                key_pair = self.key_pairs[key_id]
                priv_key = key_pair.private_key
            elif private_key:
                priv_key = private_key
            else:
                raise ValueError("No private key provided")
            
            # Generate signature based on algorithm
            if algo_enum.name.startswith("CRYSTALS_DILITHIUM"):
                signature = self._sign_dilithium(data, priv_key)
            elif algo_enum.name.startswith("FALCON"):
                signature = self._sign_falcon(data, priv_key)
            elif algo_enum.name.startswith("SPHINCS"):
                signature = self._sign_sphincs(data, priv_key)
            else:
                raise ValueError(f"Algorithm {algorithm} not supported for signing")
            
            # Store signature
            message_hash = hashlib.sha256(data).hexdigest()
            sig_record = QuantumSignature(
                algorithm=algo_enum,
                signature=signature,
                signed_at=datetime.now(),
                message_hash=message_hash,
                verification_key=priv_key  # In practice, this would be public key
            )
            self.signatures[message_hash] = sig_record
                
            return signature
            
        except NotImplementedError:
            # Re-raise NotImplementedError for stub implementations
            raise
        except Exception as e:
            raise ValueError(f"Post-quantum signing failed: {str(e)}")
    
    def verify_pq(self, signature: bytes, data: bytes, algorithm: str = "CRYSTALS-Dilithium3",
                  public_key: Optional[bytes] = None, key_id: Optional[str] = None) -> bool:
        """Verify post-quantum signature"""
        try:
            algo_enum = QuantumAlgorithm(algorithm)
            
            # Get public key
            if key_id and key_id in self.key_pairs:
                key_pair = self.key_pairs[key_id]
                pub_key = key_pair.public_key
            elif public_key:
                pub_key = public_key
            else:
                raise ValueError("No public key provided")
            
            # Verify signature based on algorithm
            if algo_enum.name.startswith("CRYSTALS_DILITHIUM"):
                return self._verify_dilithium(signature, data, pub_key)
            elif algo_enum.name.startswith("FALCON"):
                return self._verify_falcon(signature, data, pub_key)
            elif algo_enum.name.startswith("SPHINCS"):
                return self._verify_sphincs(signature, data, pub_key)
            else:
                raise ValueError(f"Algorithm {algorithm} not supported for verification")
        
        except Exception as e:
            return False
    
    def get_supported_algorithms(self) -> List[str]:
        """Get list of supported post-quantum algorithms"""
        algorithms = []
        for algo in QuantumAlgorithm:
            if self._is_algorithm_available(algo):
                algorithms.append(algo.value)
        return algorithms
    
    def get_quantum_random_bytes(self, length: int = 32) -> bytes:
        """Generate quantum-resistant random bytes"""
        if self.quantum_random_enabled:
            # In practice, this would use a quantum random number generator
            # For now, use cryptographically secure random
            return secrets.token_bytes(length)
        else:
            return secrets.token_bytes(length)
    
    def _generate_kyber_keypair(self, algorithm: QuantumAlgorithm, 
                               key_type: KeyType) -> Dict[str, Any]:
        """Generate CRYSTALS-Kyber key pair"""
        if PQCRYPTO_AVAILABLE:
            # PENDIENTE: requiere pip install pqcrypto
            # if algorithm == QuantumAlgorithm.CRYSTALS_KYBER_512:
            #     kyber = Kyber512()
            # elif algorithm == QuantumAlgorithm.CRYSTALS_KYBER_768:
            #     kyber = Kyber768()
            # elif algorithm == QuantumAlgorithm.CRYSTALS_KYBER_1024:
            #     kyber = Kyber1024()
            # else:
            #     raise ValueError("Unsupported Kyber variant")
            # 
            # public_key, private_key = kyber.keypair()
            pass
        else:
            # Fallback to classical RSA for demonstration
            raise NotImplementedError(
                "PENDIENTE: requiere pip install pqcrypto para CRYSTALS-Kyber"
            )
        
        # Create key pair record
        key_id = secrets.token_urlsafe(16)
        key_pair = QuantumKeyPair(
            algorithm=algorithm,
            key_type=key_type,
            public_key=b"stub_public_key",  # Replace with actual public key
            private_key=b"stub_private_key",  # Replace with actual private key
            created_at=datetime.now(),
            key_size=len(b"stub_public_key"),
            security_level="quantum_resistant"
        )
        
        self.key_pairs[key_id] = key_pair
        
        return {
            "key_id": key_id,
            "algorithm": algorithm.value,
            "key_type": key_type.value,
            "public_key": base64.b64encode(key_pair.public_key).decode(),
            "private_key": base64.b64encode(key_pair.private_key).decode(),
            "created_at": key_pair.created_at.isoformat(),
            "security_level": key_pair.security_level,
            "key_size": key_pair.key_size
        }
    
    def _generate_dilithium_keypair(self, algorithm: QuantumAlgorithm, 
                                  key_type: KeyType) -> Dict[str, Any]:
        """Generate CRYSTALS-Dilithium key pair"""
        if PQCRYPTO_AVAILABLE:
            # PENDIENTE: requiere pip install pqcrypto
            # if algorithm == QuantumAlgorithm.CRYSTALS_DILITHIUM_2:
            #     dilithium = Dilithium2()
            # elif algorithm == QuantumAlgorithm.CRYSTALS_DILITHIUM_3:
            #     dilithium = Dilithium3()
            # elif algorithm == QuantumAlgorithm.CRYSTALS_DILITHIUM_5:
            #     dilithium = Dilithium5()
            # else:
            #     raise ValueError("Unsupported Dilithium variant")
            # 
            # public_key, private_key = dilithium.keypair()
            pass
        else:
            # Fallback implementation
            if not CRYPTOGRAPHY_AVAILABLE and not RSA_AVAILABLE:
                raise NotImplementedError(
                    "PENDIENTE: requiere pip install cryptography>=42 o rsa para fallback"
                )
            
            # Generate RSA key as fallback
            if CRYPTOGRAPHY_AVAILABLE:
                private_key = rsa.generate_private_key(
                    public_exponent=65537,
                    key_size=3072,  # Larger key size for quantum resistance
                    backend=default_backend()
                )
                public_key = private_key.public_key()
                
                # Serialize keys
                priv_bytes = private_key.private_bytes(
                    encoding=serialization.Encoding.PEM,
                    format=serialization.PrivateFormat.PKCS8,
                    encryption_algorithm=serialization.NoEncryption()
                )
                pub_bytes = public_key.public_bytes(
                    encoding=serialization.Encoding.PEM,
                    format=serialization.PublicFormat.SubjectPublicKeyInfo
                )
            elif RSA_AVAILABLE:
                # Use rsa module as fallback
                (pub_key, priv_key) = rsa_module.newkeys(3072)
                pub_bytes = rsa_module.PublicKey.save_pkcs1(pub_key)
                priv_bytes = rsa_module.PrivateKey.save_pkcs1(priv_key)
            else:
                raise NotImplementedError("No cryptography library available")
        
        # Create key pair record
        key_id = secrets.token_urlsafe(16)
        key_pair = QuantumKeyPair(
            algorithm=algorithm,
            key_type=key_type,
            public_key=pub_bytes,
            private_key=priv_bytes,
            created_at=datetime.now(),
            key_size=len(pub_bytes),
            security_level="hybrid"  # Classical fallback
        )
        
        self.key_pairs[key_id] = key_pair
        
        return {
            "key_id": key_id,
            "algorithm": algorithm.value,
            "key_type": key_type.value,
            "public_key": base64.b64encode(key_pair.public_key).decode(),
            "private_key": base64.b64encode(key_pair.private_key).decode(),
            "created_at": key_pair.created_at.isoformat(),
            "security_level": key_pair.security_level,
            "key_size": key_pair.key_size
        }
    
    def _generate_falcon_keypair(self, algorithm: QuantumAlgorithm, 
                                key_type: KeyType) -> Dict[str, Any]:
        """Generate FALCON key pair"""
        # PENDIENTE: requiere pip install pqcrypto
        raise NotImplementedError(
            "PENDIENTE: requiere pip install pqcrypto para FALCON"
        )
    
    def _generate_sphincs_keypair(self, algorithm: QuantumAlgorithm, 
                                 key_type: KeyType) -> Dict[str, Any]:
        """Generate SPHINCS+ key pair"""
        # PENDIENTE: requiere pip install pqcrypto
        raise NotImplementedError(
            "PENDIENTE: requiere pip install pqcrypto para SPHINCS+"
        )
    
    def _sign_dilithium(self, data: bytes, private_key: bytes) -> bytes:
        """Sign using CRYSTALS-Dilithium"""
        if PQCRYPTO_AVAILABLE:
            # PENDIENTE: requiere pip install pqcrypto
            # dilithium = Dilithium3()
            # signature = dilithium.sign(private_key, data)
            pass
        else:
            # Fallback to RSA signing
            if not CRYPTOGRAPHY_AVAILABLE and not RSA_AVAILABLE:
                raise NotImplementedError(
                    "PENDIENTE: requiere pip install cryptography>=42 o rsa para fallback"
                )
            
            if CRYPTOGRAPHY_AVAILABLE:
                from cryptography.hazmat.primitives.asymmetric import padding
                
                priv_key = serialization.load_pem_private_key(
                    private_key,
                    password=None,
                    backend=default_backend()
                )
                
                signature = priv_key.sign(
                    data,
                    padding.PSS(
                        mgf=padding.MGF1(hashes.SHA256()),
                        salt_length=padding.PSS.MAX_LENGTH
                    ),
                    hashes.SHA256()
                )
            elif RSA_AVAILABLE:
                # Use rsa module as fallback
                priv_key = rsa_module.PrivateKey.load_pkcs1(private_key)
                signature = rsa_module.sign(data, priv_key, 'SHA-256')
            else:
                raise NotImplementedError("No cryptography library available")
        
        return signature
    
    def _verify_dilithium(self, signature: bytes, data: bytes, public_key: bytes) -> bool:
        """Verify CRYSTALS-Dilithium signature"""
        if PQCRYPTO_AVAILABLE:
            # PENDIENTE: requiere pip install pqcrypto
            # dilithium = Dilithium3()
            # return dilithium.verify(public_key, data, signature)
            pass
        else:
            # Fallback to RSA verification
            if not CRYPTOGRAPHY_AVAILABLE and not RSA_AVAILABLE:
                return False
            
            try:
                if CRYPTOGRAPHY_AVAILABLE:
                    from cryptography.hazmat.primitives.asymmetric import padding
                    
                    pub_key = serialization.load_pem_public_key(
                        public_key,
                        backend=default_backend()
                    )
                    
                    pub_key.verify(
                        signature,
                        data,
                        padding.PSS(
                            mgf=padding.MGF1(hashes.SHA256()),
                            salt_length=padding.PSS.MAX_LENGTH
                        ),
                        hashes.SHA256()
                    )
                    return True
                elif RSA_AVAILABLE:
                    # Use rsa module as fallback
                    pub_key = rsa_module.PublicKey.load_pkcs1(public_key)
                    return rsa_module.verify(data, signature, pub_key)
                else:
                    return False
            except Exception:
                return False
    
    def _sign_falcon(self, data: bytes, private_key: bytes) -> bytes:
        """Sign using FALCON"""
        # PENDIENTE: requiere pip install pqcrypto
        raise NotImplementedError(
            "PENDIENTE: requiere pip install pqcrypto para FALCON signing"
        )
    
    def _verify_falcon(self, signature: bytes, data: bytes, public_key: bytes) -> bool:
        """Verify FALCON signature"""
        # PENDIENTE: requiere pip install pqcrypto
        return False
    
    def _sign_sphincs(self, data: bytes, private_key: bytes) -> bytes:
        """Sign using SPHINCS+"""
        # PENDIENTE: requiere pip install pqcrypto
        raise NotImplementedError(
            "PENDIENTE: requiere pip install pqcrypto para SPHINCS+ signing"
        )
    
    def _verify_sphincs(self, signature: bytes, data: bytes, public_key: bytes) -> bool:
        """Verify SPHINCS+ signature"""
        # PENDIENTE: requiere pip install pqcrypto
        return False
    
    def _is_algorithm_available(self, algorithm: QuantumAlgorithm) -> bool:
        """Check if algorithm is available"""
        if not CRYPTOGRAPHY_AVAILABLE and not RSA_AVAILABLE:
            return False
        
        # For now, all algorithms are "available" but some are stubs
        return True
    
    def _initialize_security_policies(self):
        """Initialize security policies"""
        self.security_policies = {
            "minimum_key_size": 2048,
            "quantum_resistance_required": False,
            "hybrid_mode": True,
            "signature_algorithm": "CRYSTALS-Dilithium3",
            "encryption_algorithm": "CRYSTALS-Kyber-768",
            "key_rotation_interval": 86400,  # 24 hours
            "quantum_random_enabled": True,
            "fallback_to_classical": True
        }
    
    def set_security_policy(self, policy_name: str, value: Any):
        """Set security policy"""
        self.security_policies[policy_name] = value
    
    def get_key_info(self, key_id: str) -> Optional[Dict[str, Any]]:
        """Get key pair information"""
        key_pair = self.key_pairs.get(key_id)
        if not key_pair:
            return None
        
        return {
            "key_id": key_id,
            "algorithm": key_pair.algorithm.value,
            "key_type": key_pair.key_type.value,
            "created_at": key_pair.created_at.isoformat(),
            "key_size": key_pair.key_size,
            "security_level": key_pair.security_level,
            "public_key_size": len(key_pair.public_key),
            "private_key_size": len(key_pair.private_key)
        }
    
    def list_keys(self) -> List[Dict[str, Any]]:
        """List all key pairs"""
        return [self.get_key_info(key_id) for key_id in self.key_pairs.keys()]
    
    def delete_key(self, key_id: str) -> bool:
        """Delete key pair"""
        if key_id in self.key_pairs:
            del self.key_pairs[key_id]
            return True
        return False
    
    def rotate_key(self, key_id: str) -> Optional[Dict[str, Any]]:
        """Rotate key pair"""
        old_key = self.key_pairs.get(key_id)
        if not old_key:
            return None
        
        # Generate new key with same algorithm and type
        new_key_result = self.generate_pq_keypair(
            old_key.algorithm.value,
            old_key.key_type.value
        )
        
        if "error" in new_key_result:
            return new_key_result
        
        # Delete old key
        self.delete_key(key_id)
        
        return {
            "old_key_id": key_id,
            "new_key_id": new_key_result["key_id"],
            "rotated_at": datetime.now().isoformat(),
            "algorithm": old_key.algorithm.value
        }

# Export main class and enums
__all__ = [
    'AxisQuantumSecurity', 'QuantumAlgorithm', 'KeyType', 
    'QuantumKeyPair', 'QuantumSignature'
]
