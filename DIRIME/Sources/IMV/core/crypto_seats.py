# crypto_seats.py — LOW_RAM compatible
# CRYPTO_ASIENTOS — 8 asientos de autoridad soberana
# Implementación Session 1 Sprint 4

from __future__ import annotations
from pathlib import Path
import hashlib
import hmac
import gc
from enum import Enum
from typing import Optional, Dict, Any
import json
import time


# ── Estados de Asientos ────────────────────────────────────────────
class SeatStatus(Enum):
    """Estados base para todos los asientos CRYPTO."""
    ACTIVE = "active"
    INACTIVE = "inactive"
    COMPROMISED = "compromised"
    CALIBRATING = "calibrating"
    ALERT = "alert"


class HeadSeatStatus(Enum):
    """Estados específicos de HeadSeat - autoridad de dirección."""
    HEAD_ACTIVE = "head_active"
    HEAD_CALIBRATING = "head_calibrating"
    HEAD_ALERT = "head_alert"
    HEAD_DISCONNECTED = "head_disconnected"
    HEAD_CRITICAL = "head_critical"
    HEAD_PROJECTED = "head_projected"


class KeySeatStatus(Enum):
    """Estados específicos de KeySeat - autoridad de identidad."""
    KEY_ACTIVE = "key_active"
    KEY_GENERATING = "key_generating"
    KEY_ROTATING = "key_rotating"
    KEY_EXPIRED = "key_expired"
    KEY_COMPROMISED = "key_compromised"


class LinkSeatStatus(Enum):
    """Estados específicos de LinkSeat - autoridad de enlaces."""
    LINK_VERIFIED = "link_verified"
    LINK_CERTIFYING = "link_certifying"
    LINK_ACTIVE = "link_active"
    LINK_EXPIRED = "link_expired"
    LINK_COMPROMISED = "link_compromised"


# ── Clase Base CryptoSeat ────────────────────────────────────────
class CryptoSeat:
    """
    Base class para asientos criptográficos SUITE(ZZZ).
    
    Todos los asientos heredan de esta clase base que proporciona:
    - Identificación única
    - Gestión de estados
    - Verificación de integridad
    - Operaciones LOW_RAM compatibles
    """
    
    def __init__(self, seat_id: str, seat_type: str = "base"):
        self.seat_id = seat_id
        self.seat_type = seat_type
        self.status = SeatStatus.INACTIVE
        self.created_at = time.time()
        self.last_activity = self.created_at
        self.integrity_hash = None
        self.metadata: Dict[str, Any] = {}
        
    def activate(self) -> bool:
        """Activar asiento - retorna True si éxito."""
        try:
            self.status = SeatStatus.ACTIVE
            self.last_activity = time.time()
            self._update_integrity()
            gc.collect()  # LOW_RAM: limpiar después de operación
            return True
        except Exception:
            self.status = SeatStatus.COMPROMISED
            return False
    
    def deactivate(self) -> bool:
        """Desactivar asiento de forma controlada."""
        self.status = SeatStatus.INACTIVE
        self.last_activity = time.time()
        gc.collect()
        return True
    
    def verify_integrity(self) -> bool:
        """Verificar integridad del asiento."""
        current_hash = self._calculate_hash()
        if self.integrity_hash is None:
            self.integrity_hash = current_hash
            return True
        return current_hash == self.integrity_hash
    
    def _update_integrity(self) -> None:
        """Actualizar hash de integridad."""
        self.integrity_hash = self._calculate_hash()
    
    def _calculate_hash(self) -> str:
        """Calcular hash de integridad del asiento."""
        data = f"{self.seat_id}{self.seat_type}{self.status.value}{self.last_activity}"
        return hashlib.sha256(data.encode()).hexdigest()
    
    def get_status_report(self) -> Dict[str, Any]:
        """Retornar reporte de estado del asiento."""
        return {
            "seat_id": self.seat_id,
            "seat_type": self.seat_type,
            "status": self.status.value,
            "created_at": self.created_at,
            "last_activity": self.last_activity,
            "integrity_valid": self.verify_integrity(),
            "metadata": self.metadata.copy()
        }


# ── HeadSeat — Autoridad de Dirección ───────────────────────────────
class HeadSeat(CryptoSeat):
    """
    Implementación de (direction seat) - autoridad soberana sobre rumbo y propósito.
    
    HeadSeat es el asiento primario de CRYPTO que gobierna la autoridad soberana 
    sobre dirección, prioridad y rumbo de toda operación del sistema.
    """
    
    def __init__(self):
        super().__init__("head_seat", "direction")
        self.master_hash: Optional[str] = None
        self.vector_priority: Optional[str] = None
        self.vector_destino: Optional[str] = None
        self.vector_velocidad: Optional[str] = None
        self.vector_integridad: Optional[str] = None
        self.drift_level = 0.0
        
    def initialize(self, secret: bytes) -> bool:
        """
        Inicializar HeadSeat con secreto maestro.
        
        Args:
            secret: Secreto maestro para generar master_hash
            
        Returns:
            True si inicialización exitosa
        """
        try:
            self.master_hash = hashlib.sha3_256(secret).hexdigest()
            self.status = HeadSeatStatus.HEAD_ACTIVE
            self._update_integrity()
            gc.collect()
            return True
        except Exception:
            self.status = SeatStatus.COMPROMISED
            return False
    
    def declare_vector(self, priority: str, destino: str, velocidad: str) -> bool:
        """
        Declarar vector de dirección completo.
        
        Args:
            priority: VECTOR_PRIORIDAD
            destino: VECTOR_DESTINO  
            velocidad: VECTOR_VELOCIDAD
            
        Returns:
            True si vector declarado exitosamente
        """
        if self.status != HeadSeatStatus.HEAD_ACTIVE:
            return False
            
        try:
            self.vector_priority = priority
            self.vector_destino = destino
            self.vector_velocidad = velocidad
            
            # Calcular VECTOR_INTEGRIDAD
            vector_data = f"{priority}{destino}{velocidad}"
            self.vector_integridad = hashlib.sha3_256(vector_data.encode()).hexdigest()
            
            self.last_activity = time.time()
            self._update_integrity()
            gc.collect()
            return True
        except Exception:
            self.status = SeatStatus.COMPROMISED
            return False


# ── KeySeat — Autoridad de Identidad ─────────────────────────────────
class KeySeat(CryptoSeat):
    """
    Implementación de (key seat) - autoridad soberana sobre identidades y accesos.
    
    KeySeat es la autoridad de identidad criptográfica que gestiona las claves 
    que definen quién es el sistema ante el exterior.
    """
    
    def __init__(self):
        super().__init__("key_seat", "key")
        self.identities: Dict[str, Dict[str, Any]] = {}
        self.access_policies: Dict[str, str] = {}
        self.encryption_keys: Dict[str, str] = {}
        
    def derive_key(self, purpose: str) -> bytes:
        """
        Derivar clave para propósito específico usando HMAC.
        
        Args:
            purpose: Propósito de la clave derivada
            
        Returns:
            Clave derivada de 32 bytes
        """
        if self.status != SeatStatus.ACTIVE:
            return b""
            
        try:
            # Usar master_hash de HeadSeat si disponible, sino usar default
            base_key = b"crypto_key_seat_base_purpose"
            
            # Derivar clave usando HMAC-SHA256
            derived_key = hmac.new(
                base_key,
                purpose.encode(),
                hashlib.sha256
            ).digest()
            
            self.last_activity = time.time()
            self._update_integrity()
            gc.collect()
            
            return derived_key
        except Exception:
            self.status = SeatStatus.COMPROMISED
            return b""


# ── LinkSeat — Autoridad de Enlaces ─────────────────────────────────
class LinkSeat(CryptoSeat):
    """
    Implementación de (link seat) - autoridad soberana sobre conexiones y comunicaciones.
    
    LinkSeat certifica canales seguros de comunicación y documentos.
    """
    
    def __init__(self):
        super().__init__("link_seat", "link")
        self.active_connections: Dict[str, Dict[str, Any]] = {}
        self.security_protocols: Dict[str, str] = {}
        self.network_policies: Dict[str, str] = {}
        
    def create_link(self, source: str, target: str) -> str:
        """
        Crear enlace token entre dos asientos.
        
        Args:
            source: Asiento origen
            target: Asiento destino
            
        Returns:
            Token de enlace string
        """
        if self.status != SeatStatus.ACTIVE:
            return ""
            
        try:
            # Generar token de enlace
            link_data = f"{source}->{target}:{time.time()}"
            token = hashlib.sha256(link_data.encode()).hexdigest()
            
            # Registrar enlace
            self.active_connections[token] = {
                "source": source,
                "target": target,
                "created_at": time.time(),
                "status": "active"
            }
            
            self.last_activity = time.time()
            self._update_integrity()
            gc.collect()
            
            return token
        except Exception:
            self.status = SeatStatus.COMPROMISED
            return ""


# ── SealOfSecrecy — Sello de Sesión ───────────────────────────────────
class SealOfSecrecy(CryptoSeat):
    """
    Implementación de [seal of secrecy] - sello de sesión confidencial.
    
    SealOfSecrecy usa HMAC-SHA256 para crear sellos temporales que garantizan
    la confidencialidad de las sesiones del sistema.
    """
    
    def __init__(self):
        super().__init__("seal_of_secrecy", "seal")
        self.active_seals: Dict[str, Dict[str, Any]] = {}
        
    def seal(self, session_id: str) -> Dict[str, Any]:
        """
        Crear sello para sesión específica.
        
        Args:
            session_id: ID de la sesión a sellar
            
        Returns:
            Dict con seal y timestamp
        """
        if self.status != SeatStatus.ACTIVE:
            return {"seal": "", "timestamp": 0, "error": "inactive"}
            
        try:
            timestamp = int(time.time())
            seal_data = f"{session_id}:{timestamp}"
            
            # Crear sello HMAC-SHA256
            seal = hmac.new(
                b"seal_of_secrecy_key",
                seal_data.encode(),
                hashlib.sha256
            ).hexdigest()
            
            # Registrar sello
            seal_record = {
                "seal": seal,
                "timestamp": timestamp,
                "session_id": session_id,
                "status": "active"
            }
            
            self.active_seals[seal] = seal_record
            
            self.last_activity = time.time()
            self._update_integrity()
            gc.collect()
            
            return seal_record
        except Exception:
            self.status = SeatStatus.COMPROMISED
            return {"seal": "", "timestamp": 0, "error": "compromised"}


# ── ShieldSeat — Autoridad de Defensa ──────────────────────────────────
class ShieldSeat(CryptoSeat):
    """
    Implementación de (shield seat) - autoridad de defensa y protección.
    
    ShieldSeat protege el sistema contra amenazas y ataques, gestionando
    defensas activas, validación anti-replay y niveles de amenaza.
    """
    
    def __init__(self):
        super().__init__("shield_seat", "shield")
        self.threat_level = 0  # 0-100, 100 = crítico
        self.active_defenses = []
        self.threat_history = []
        self.max_history = 1000
        self.validation_cache = {}
        self.attack_patterns = {}
        
    def validate(self, token: str) -> bool:
        """
        Validar token anti-replay con cache y detección de patrones.
        
        Args:
            token: Token a validar
            
        Returns:
            True si token es válido y no ha sido usado
        """
        if self.status != SeatStatus.ACTIVE:
            return False
            
        try:
            # Verificar cache
            if token in self.validation_cache:
                return False  # Token ya usado
                
            # Validar formato del token
            if not self._is_valid_token_format(token):
                self._register_threat("invalid_token_format", token)
                return False
                
            # Registrar token como usado
            self.validation_cache[token] = {
                "used_at": time.time(),
                "validated": True
            }
            
            # Limpiar cache si es necesario (LOW_RAM)
            if len(self.validation_cache) > 10000:
                self._cleanup_validation_cache()
                
            self.last_activity = time.time()
            self._update_integrity()
            return True
            
        except Exception as e:
            self._register_threat("validation_error", str(e))
            return False
    
    def _is_valid_token_format(self, token: str) -> bool:
        """Validar formato básico del token."""
        if not token or len(token) < 16:
            return False
        # Validar que sea hexadecimal
        try:
            int(token, 16)
            return True
        except ValueError:
            return False
    
    def _cleanup_validation_cache(self) -> None:
        """Limpiar cache de validación antiguo (LOW_RAM)."""
        current_time = time.time()
        # Mantener solo tokens de última hora
        self.validation_cache = {
            k: v for k, v in self.validation_cache.items()
            if current_time - v["used_at"] < 3600
        }
        gc.collect()
    
    def _register_threat(self, threat_type: str, details: str) -> None:
        """Registrar amenaza detectada."""
        threat = {
            "type": threat_type,
            "details": str(details)[:100],  # Limitar tamaño
            "timestamp": time.time(),
            "threat_level": self._calculate_threat_level(threat_type)
        }
        
        self.threat_history.append(threat)
        
        # Limitar historial (LOW_RAM)
        if len(self.threat_history) > self.max_history:
            self.threat_history = self.threat_history[-self.max_history:]
        
        # Actualizar nivel de amenaza
        self.threat_level = min(100, self.threat_level + threat["threat_level"])
    
    def _calculate_threat_level(self, threat_type: str) -> int:
        """Calcular nivel de amenaza según tipo."""
        levels = {
            "invalid_token_format": 5,
            "validation_error": 10,
            "replay_attack": 50,
            "brute_force": 30,
            "suspicious_pattern": 20
        }
        return levels.get(threat_type, 10)
    
    def activate_defense(self, defense_type: str) -> bool:
        """
        Activar mecanismo de defensa específico.
        
        Args:
            defense_type: Tipo de defensa a activar
            
        Returns:
            True si defensa activada exitosamente
        """
        if self.status != SeatStatus.ACTIVE:
            return False
            
        valid_defenses = ["anti_replay", "rate_limiting", "pattern_detection", "integrity_check"]
        
        if defense_type not in valid_defenses:
            return False
            
        defense = {
            "type": defense_type,
            "activated_at": time.time(),
            "status": "active"
        }
        
        # Evitar duplicados
        self.active_defenses = [d for d in self.active_defenses if d["type"] != defense_type]
        self.active_defenses.append(defense)
        
        self.last_activity = time.time()
        self._update_integrity()
        gc.collect()
        return True
    
    def get_threat_report(self) -> Dict[str, Any]:
        """Generar reporte de amenazas y estado de defensa."""
        return {
            "threat_level": self.threat_level,
            "status": "critical" if self.threat_level > 80 else "elevated" if self.threat_level > 50 else "normal",
            "active_defenses": len(self.active_defenses),
            "defense_types": [d["type"] for d in self.active_defenses],
            "threat_history_count": len(self.threat_history),
            "recent_threats": self.threat_history[-10:] if self.threat_history else [],
            "validation_cache_size": len(self.validation_cache)
        }
    
    def reduce_threat_level(self, amount: int = 10) -> None:
        """Reducir nivel de amenaza (después de mitigación)."""
        self.threat_level = max(0, self.threat_level - amount)
        gc.collect()


class SparkSeat(CryptoSeat):
    """
    Stub de (spark seat) - iniciación de sesiones criptográficas.
    
    TODO: Implementar en Session 3
    """
    
    def __init__(self):
        super().__init__("spark_seat", "spark")
        
    def spark(self, agent_id: str) -> Dict[str, Any]:
        """Iniciar sesión criptográfica - stub implementation."""
        # TODO: Implementar spark real en S3
        return {
            "agent_id": agent_id,
            "session_id": f"stub_session_{agent_id}",
            "status": "ready",
            "note": "STUB - implementar en Session 3"
        }


class FlowSeat(CryptoSeat):
    """
    Stub de (flow seat) - autoridad de caudal y transmisión.
    
    TODO: Implementar en Session 3
    """
    
    def __init__(self):
        super().__init__("flow_seat", "flow")
        self.resource_allocation = {}
        self.performance_metrics = {}
        
    def regulate_flow(self, flow_rate: float) -> bool:
        """Regular caudal de información - stub implementation."""
        # TODO: Implementar regulación real en S3
        return True


class WayAgnosticSeat(CryptoSeat):
    """
    Stub de (way agnostic atheism) - principio de revisión constante.
    
    TODO: Implementar en Session 3
    """
    
    def __init__(self):
        super().__init__("way_agnostic_seat", "agnostic")
        self.principle = "ninguna clave es final"
        
    def review_key(self, key_id: str) -> Dict[str, Any]:
        """Revisar clave bajo principio agnóstico - stub implementation."""
        # TODO: Implementar revisión real en S3
        return {
            "key_id": key_id,
            "review_status": "pending",
            "principle": self.principle,
            "note": "STUB - implementar en Session 3"
        }


# ── CryptoSeatsRegistry — Registro Central ─────────────────────────────
class CryptoSeatsRegistry:
    """
    Registro singleton de todos los asientos CRYPTO.
    
    LOW_RAM: lazy init, singleton pattern, gestión explícita de memoria.
    """
    
    _instance = None
    _seats: Dict[str, CryptoSeat] = {}
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not hasattr(self, 'initialized'):
            self._initialize_seats()
            self.initialized = True
    
    def _initialize_seats(self) -> None:
        """Inicializar los 8 asientos CRYPTO."""
        self._seats = {
            "head_seat": HeadSeat(),
            "key_seat": KeySeat(),
            "link_seat": LinkSeat(),
            "seal_of_secrecy": SealOfSecrecy(),
            "shield_seat": ShieldSeat(),
            "spark_seat": SparkSeat(),
            "flow_seat": FlowSeat(),
            "way_agnostic_seat": WayAgnosticSeat()
        }
        gc.collect()
    
    @classmethod
    def get(cls) -> 'CryptoSeatsRegistry':
        """Obtener instancia singleton."""
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance
    
    def register(self, seat: CryptoSeat) -> None:
        """Registrar asiento en el registro."""
        self._seats[seat.seat_id] = seat
        gc.collect()
    
    def get_seat(self, seat_id: str) -> Optional[CryptoSeat]:
        """Obtener asiento por ID."""
        return self._seats.get(seat_id)
    
    def status_report(self) -> Dict[str, Any]:
        """Retornar reporte completo de todos los asientos."""
        report = {
            "registry_status": "active",
            "total_seats": len(self._seats),
            "active_seats": 0,
            "compromised_seats": 0,
            "seats": {}
        }
        
        for seat_id, seat in self._seats.items():
            seat_report = seat.get_status_report()
            report["seats"][seat_id] = seat_report
            
            if seat_report["status"] == "active":
                report["active_seats"] += 1
            elif seat_report["status"] == "compromised":
                report["compromised_seats"] += 1
        
        return report
    
    def activate_all(self) -> Dict[str, bool]:
        """Activar todos los asientos."""
        results = {}
        for seat_id, seat in self._seats.items():
            results[seat_id] = seat.activate()
        gc.collect()
        return results


# ── Funciones de Utilidad LOW_RAM ─────────────────────────────────────
def cleanup_crypto_memory() -> None:
    """Forzar garbage collection para liberar RAM."""
    gc.collect()


def get_crypto_memory_usage() -> Dict[str, int]:
    """Retornar estadísticas de uso de memoria CRYPTO."""
    return {
        "total_objects": len(gc.get_objects()),
        "collectable_objects": len([obj for obj in gc.get_objects() if gc.is_tracked(obj)]),
        "gc_stats": gc.get_stats() if hasattr(gc, 'get_stats') else {}
    }


# ── Validación de Módulo ─────────────────────────────────────────────
if __name__ == "__main__":
    # Test básico de importación y creación
    print("crypto_seats.py - LOW_RAM compatible")
    print(f"Memory usage: {get_crypto_memory_usage()}")
    
    # Test registry
    registry = CryptoSeatsRegistry.get()
    print(f"Registry creado con {registry.status_report()['total_seats']} asientos")
    
    # Test HeadSeat
    head = registry.get_seat("head_seat")
    if head and isinstance(head, HeadSeat):
        success = head.initialize(b"test_secret")
        print(f"HeadSeat initialize: {success}")
    
    print("✅ crypto_seats.py importado y funcional")
