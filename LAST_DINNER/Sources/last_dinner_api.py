"""
last_dinner_api.py - API del Protocolo LAST_DINNER
Capa 3 - Protocolo de comunicación

Usa DIRIMEAPI para persistencia y COOKIE_DOG para seguridad.
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
import uuid
import sys
import os

# Imports de capas inferiores
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..', 'LACHO', 'Sources'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..', 'DIRIME', 'IMV', 'core'))
from lacho_api import LACHOAPI
from dirime_api import DIRIMEAPI


@dataclass
class Session:
    """Sesión de protocolo LAST_DINNER"""
    session_id: str
    client_id: str
    created_at: datetime
    expires_at: datetime
    status: str  # active, closed, expired
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Message:
    """Mensaje del protocolo"""
    message_id: str
    session_id: str
    sender: str
    recipient: str
    content: str
    timestamp: datetime
    signature: str  # Firma COOKIE_DOG
    validated: bool = False


@dataclass
class DeliveryResult:
    """Resultado de entrega de mensaje"""
    delivered: bool
    message_id: str
    recipient_received: bool
    errors: List[str]
    latency_ms: float


class LastDinnerAPI:
    """
    API del Protocolo LAST_DINNER
    
    Protocolo de comunicación entre componentes del ecosistema.
    Usa DIRIMEAPI para persistencia y puede integrar COOKIE_DOG para seguridad.
    """
    
    VERSION = "1.0.0"
    
    def __init__(self, dirime_api: Optional[DIRIMEAPI] = None, cookie_dog_api=None):
        self.dirime = dirime_api or DIRIMEAPI()
        self.cookie_dog = cookie_dog_api  # Opcional
        self.sessions: Dict[str, Session] = {}
        self.messages: Dict[str, Message] = {}
    
    def init_session(self, client_id: str, ttl_minutes: int = 60) -> Session:
        """
        Inicializa sesión de protocolo
        
        Crea nueva sesión con token único.
        """
        from datetime import timedelta
        
        session = Session(
            session_id=str(uuid.uuid4())[:8],
            client_id=client_id,
            created_at=datetime.now(),
            expires_at=datetime.now() + timedelta(minutes=ttl_minutes),
            status="active",
            metadata={"protocol_version": self.VERSION}
        )
        
        self.sessions[session.session_id] = session
        
        # Registrar en ledger si DIRIME disponible
        if self.dirime:
            self.dirime.record_ledger({
                "type": "session_init",
                "session_id": session.session_id,
                "client_id": client_id
            })
        
        return session
    
    def validate_token(self, token: str) -> bool:
        """
        Valida token de sesión
        
        Usa COOKIE_DOG si está disponible, sino validación básica.
        """
        # Validar sesión existe
        if token not in self.sessions:
            return False
        
        session = self.sessions[token]
        
        # Verificar expiración
        if datetime.now() > session.expires_at:
            session.status = "expired"
            return False
        
        # Si COOKIE_DOG disponible, validación adicional
        if self.cookie_dog:
            return self.cookie_dog.validate_session_token(token)
        
        return True
    
    def send_message(self, session_id: str, recipient: str, content: str) -> DeliveryResult:
        """
        Envía mensaje vía protocolo
        
        Valida sesión, firma mensaje, entrega.
        """
        import time
        t0 = time.time()
        errors = []
        
        # Validar sesión
        if not self.validate_token(session_id):
            errors.append("Sesión inválida o expirada")
            return DeliveryResult(False, "", False, errors, 0)
        
        session = self.sessions[session_id]
        
        # Crear mensaje
        message = Message(
            message_id=str(uuid.uuid4())[:12],
            session_id=session_id,
            sender=session.client_id,
            recipient=recipient,
            content=content,
            timestamp=datetime.now(),
            signature=self._sign_message(content),
            validated=True
        )
        
        self.messages[message.message_id] = message
        
        # Simular entrega (en producción: envío real)
        recipient_received = True  # Simulado
        
        latency = (time.time() - t0) * 1000
        
        return DeliveryResult(
            delivered=True,
            message_id=message.message_id,
            recipient_received=recipient_received,
            errors=errors,
            latency_ms=latency
        )
    
    def _sign_message(self, content: str) -> str:
        """Firma mensaje (simulado)"""
        import hashlib
        return hashlib.sha256(content.encode()).hexdigest()[:16]
    
    def get_session_messages(self, session_id: str) -> List[Message]:
        """Obtiene mensajes de una sesión"""
        return [m for m in self.messages.values() if m.session_id == session_id]
    
    def close_session(self, session_id: str) -> bool:
        """Cierra sesión de protocolo"""
        if session_id in self.sessions:
            self.sessions[session_id].status = "closed"
            return True
        return False
    
    def get_protocol_stats(self) -> Dict[str, Any]:
        """Estadísticas del protocolo"""
        return {
            "active_sessions": sum(1 for s in self.sessions.values() if s.status == "active"),
            "total_messages": len(self.messages),
            "version": self.VERSION
        }


# Singleton
_last_dinner_api = None

def get_last_dinner_api(dirime_api=None, cookie_dog_api=None) -> LastDinnerAPI:
    """Obtiene instancia singleton de LastDinnerAPI"""
    global _last_dinner_api
    if _last_dinner_api is None:
        _last_dinner_api = LastDinnerAPI(dirime_api, cookie_dog_api)
    return _last_dinner_api


if __name__ == "__main__":
    # Prueba
    from dirime_api import DIRIMEAPI, LACHOAPI
    
    lacho = LACHOAPI()
    dirime = DIRIMEAPI(lacho)
    ld = LastDinnerAPI(dirime)
    
    # Crear sesión
    session = ld.init_session("client_001")
    print(f"Session: {session.session_id}")
    
    # Enviar mensaje
    result = ld.send_message(session.session_id, "server", "Hola protocolo!")
    print(f"Delivered: {result.delivered}, Latency: {result.latency_ms:.2f}ms")
