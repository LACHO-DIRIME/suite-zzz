"""
LAST_DINNER/last_dinner/protocol.py
Handshake con COOKIE_DOG. stdlib-only.
Valida que un token COOKIE_DOG sea válido antes de abrir sesión LAST_DINNER.
"""
import time
from typing import Optional, Dict, Any

class LDProtocol:
    """
    Protocolo de integración LAST_DINNER ↔ COOKIE_DOG.
    Si COOKIE_DOG no está disponible, opera en modo autónomo.
    """
    def __init__(self, cookie_dog=None):
        self._cd = cookie_dog  # Instancia CookieDog, puede ser None
        self._autonomous = cookie_dog is None
        self._handshakes: Dict[str, dict] = {}

    def handshake(self, token_id: str, session_id_ld: str) -> dict:
        """
        Valida token COOKIE_DOG antes de abrir sesión LAST_DINNER.
        En modo autónomo siempre acepta (útil para tests sin CookieDog).
        """
        if self._autonomous:
            result = {
                "accepted": True,
                "mode": "autonomous",
                "token_id": token_id,
                "session_ld": session_id_ld,
                "ts": time.time(),
            }
        else:
            valid = self._cd.validate_token(token_id)
            result = {
                "accepted": valid,
                "mode": "cookie_dog",
                "token_id": token_id,
                "session_ld": session_id_ld,
                "ts": time.time(),
            }
        self._handshakes[session_id_ld] = result
        return result

    def revoke_on_seal(self, token_id: str, session_id_ld: str) -> bool:
        """
        Al sellar sesión LAST_DINNER, revoca el token COOKIE_DOG asociado.
        Garantía soberana: token de sesión sellada no reutilizable.
        """
        if self._autonomous or self._cd is None:
            return True  # Modo autónomo: simular revocación
        return self._cd.revoke_token(token_id)

    def get_handshake(self, session_id_ld: str) -> Optional[dict]:
        return self._handshakes.get(session_id_ld)

    def status(self) -> dict:
        return {
            "component": "LD_PROTOCOL",
            "mode": "autonomous" if self._autonomous else "cookie_dog",
            "handshakes": len(self._handshakes),
            "accepted": sum(1 for h in self._handshakes.values() if h.get("accepted")),
        }
