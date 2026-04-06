"""
cookie_dog_api.py - API de Seguridad COOKIE_DOG
Capa 3 - Protocolo de seguridad

Zero Trust Model, validación continua.
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from datetime import datetime, timedelta
import hashlib
import secrets


@dataclass
class ValidationResult:
    """Resultado de validación de seguridad"""
    is_valid: bool
    risk_level: str  # low, medium, high, critical
    confidence: float
    checks_passed: List[str]
    checks_failed: List[str]


@dataclass
class SecurityToken:
    """Token de seguridad COOKIE_DOG"""
    token_id: str
    claims: Dict[str, Any]
    expires_at: datetime
    signature: str
    issued_by: str


class CookieDogAPI:
    """
    API de Seguridad COOKIE_DOG
    
    Zero Trust Model:
    - NEVER_TRUST_ALWAYS_VERIFY
    - Continuous authentication
    - Risk-based access control
    """
    
    VERSION = "1.0.0"
    
    def __init__(self):
        self.tokens: Dict[str, SecurityToken] = {}
        self.sessions: Dict[str, Dict] = {}
        self.risk_threshold = 0.7
    
    def validate_session_token(self, token: str) -> ValidationResult:
        """
        Valida token de sesión con Zero Trust
        
        Verifica firma, expiración, y riesgo.
        """
        checks_passed = []
        checks_failed = []
        
        # Verificar existencia
        if token not in self.tokens:
            return ValidationResult(
                is_valid=False,
                risk_level="critical",
                confidence=0.0,
                checks_passed=[],
                checks_failed=["token_not_found"]
            )
        
        security_token = self.tokens[token]
        
        # Verificar expiración
        if datetime.now() > security_token.expires_at:
            checks_failed.append("token_expired")
        else:
            checks_passed.append("token_not_expired")
        
        # Verificar firma
        expected_sig = self._calculate_signature(security_token)
        if security_token.signature == expected_sig:
            checks_passed.append("signature_valid")
        else:
            checks_failed.append("signature_invalid")
        
        # Calcular riesgo
        risk = self._assess_risk(security_token)
        
        is_valid = len(checks_failed) == 0 and risk != "critical"
        
        return ValidationResult(
            is_valid=is_valid,
            risk_level=risk,
            confidence=len(checks_passed) / (len(checks_passed) + len(checks_failed)),
            checks_passed=checks_passed,
            checks_failed=checks_failed
        )
    
    def _calculate_signature(self, token: SecurityToken) -> str:
        """Calcula firma esperada del token"""
        data = f"{token.token_id}:{token.claims}:{token.expires_at}"
        return hashlib.sha256(data.encode()).hexdigest()[:32]
    
    def _assess_risk(self, token: SecurityToken) -> str:
        """Evalúa nivel de riesgo del token"""
        # Lógica de riesgo simplificada
        if "admin" in token.claims.get("role", ""):
            return "low"  # Admin tokens son de menor riesgo (más verificados)
        
        # Verificar antigüedad
        age = (datetime.now() - (token.expires_at - timedelta(hours=1))).total_seconds()
        if age > 3600:  # Más de 1 hora
            return "medium"
        
        return "low"
    
    def generate_token(self, claims: Dict[str, Any], ttl_hours: int = 1) -> SecurityToken:
        """
        Genera nuevo token de seguridad
        
        Crea token con claims y firma.
        """
        token_id = secrets.token_hex(16)
        
        token = SecurityToken(
            token_id=token_id,
            claims=claims,
            expires_at=datetime.now() + timedelta(hours=ttl_hours),
            signature="",  # Se calcula después
            issued_by="cookie_dog_v1"
        )
        
        # Calcular firma
        token.signature = self._calculate_signature(token)
        
        self.tokens[token_id] = token
        return token
    
    def check_integrity(self, data: bytes, signature: bytes) -> bool:
        """
        Verifica integridad de datos
        
        HMAC simplificado.
        """
        expected = hashlib.sha256(data).digest()
        return secrets.compare_digest(expected, signature)
    
    def revoke_token(self, token_id: str) -> bool:
        """Revoca token de seguridad"""
        if token_id in self.tokens:
            del self.tokens[token_id]
            return True
        return False
    
    def get_security_stats(self) -> Dict[str, Any]:
        """Estadísticas de seguridad"""
        return {
            "active_tokens": len(self.tokens),
            "zero_trust_model": "enabled",
            "version": self.VERSION,
            "risk_threshold": self.risk_threshold
        }


# Singleton
_cookie_dog_api = None

def get_cookie_dog_api() -> CookieDogAPI:
    """Obtiene instancia singleton de CookieDogAPI"""
    global _cookie_dog_api
    if _cookie_dog_api is None:
        _cookie_dog_api = CookieDogAPI()
    return _cookie_dog_api


if __name__ == "__main__":
    # Prueba
    cd = CookieDogAPI()
    
    # Generar token
    token = cd.generate_token({"user_id": "123", "role": "user"})
    print(f"Token: {token.token_id}")
    
    # Validar
    result = cd.validate_session_token(token.token_id)
    print(f"Valid: {result.is_valid}, Risk: {result.risk_level}")
    
    # Verificar integridad
    data = b"datos importantes"
    sig = hashlib.sha256(data).digest()
    integrity = cd.check_integrity(data, sig)
    print(f"Integrity: {integrity}")
