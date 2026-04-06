"""10197216CKKDG core.py - stdlib-only implementation"""
import hashlib, time
from dataclasses import dataclass, field
from typing import Optional, Dict

@dataclass
class CookieToken:
    token_id: str
    session_id: str
    created_at: float
    expires_at: float
    valid: bool = True

    def is_expired(self) -> bool:
        return time.time() > self.expires_at

    def to_dict(self) -> dict:
        return {"token_id": self.token_id, "session_id": self.session_id,
                "created_at": self.created_at, "expires_at": self.expires_at,
                "valid": self.valid and not self.is_expired()}

@dataclass
class CookieSession:
    session_id: str
    user_alias: str  # Solo alias públicos — nunca nombres internos
    created_at: float
    tokens: Dict[str, CookieToken] = field(default_factory=dict)
    active: bool = True

    def add_token(self, ttl: int = 3600) -> CookieToken:
        tid = hashlib.sha256(f"{self.session_id}{time.time()}".encode()).hexdigest()[:32]
        t = CookieToken(token_id=tid, session_id=self.session_id,
                        created_at=time.time(), expires_at=time.time() + ttl)
        self.tokens[tid] = t
        return t

    def get_valid_token(self) -> Optional[CookieToken]:
        return next((t for t in self.tokens.values()
                     if not t.is_expired() and t.valid), None)

class CookieDog:
    """10197216CKKDG soberano. Alias: 10197216CKKDG. stdlib-only."""
    def __init__(self):
        self.sessions: Dict[str, CookieSession] = {}
        self._counter = 0
        from api.cookie_dog.revocation import RevocationList
        self._revocation_list = RevocationList()
        from api.cookie_dog.audit import AuditTrail
        self._audit = AuditTrail()

    def create_session(self, user_alias: str) -> CookieSession:
        self._counter += 1
        sid = hashlib.sha256(f"{user_alias}{time.time()}{self._counter}".encode()).hexdigest()[:24]
        s = CookieSession(session_id=sid, user_alias=user_alias, created_at=time.time())
        self.sessions[sid] = s
        return s

    def get_session(self, session_id: str) -> Optional[CookieSession]:
        return self.sessions.get(session_id)

    def validate_token(self, token_id: str) -> bool:
        return any(
            token_id in s.tokens and not s.tokens[token_id].is_expired() and s.tokens[token_id].valid
            for s in self.sessions.values()
        )

    def revoke_token(self, token_id: str) -> bool:
        for s in self.sessions.values():
            if token_id in s.tokens:
                s.tokens[token_id].valid = False
                return True
        return False

    def close_session(self, session_id: str) -> bool:
        if session_id in self.sessions:
            self.sessions[session_id].active = False
            return True
        return False

    def status(self) -> dict:
        valid = sum(1 for s in self.sessions.values()
                    for t in s.tokens.values() if not t.is_expired() and t.valid)
        return {"component": "10197216CKKDG", "alias": "10197216CKKDG",
                "total_sessions": len(self.sessions),
                "active_sessions": sum(1 for s in self.sessions.values() if s.active),
                "valid_tokens": valid}

# --- Persistence integration (sec. 8.11) ---
def _bind_persistence(cookie_dog_instance, db_path: str = None):
    """
    Vincula una instancia CookieDog a persistence sqlite3.
    Llama una vez por instancia. Bajo RAM: no carga todo en memoria.
    """
    from api.cookie_dog.persistence import (
        set_db_path, init_db, save_session, save_token,
        revoke_token_db, audit_log
    )
    if db_path:
        set_db_path(db_path)
    init_db()

    _orig_create = cookie_dog_instance.create_session.__func__
    _orig_revoke = cookie_dog_instance.revoke_token.__func__

    def create_session_persistent(self, user_alias: str):
        s = _orig_create(self, user_alias)
        save_session(s.session_id, s.user_alias, s.created_at)
        audit_log("SESSION_CREATE", s.session_id, "", f"user={user_alias}")
        return s

    def revoke_token_persistent(self, token_id: str) -> bool:
        result = _orig_revoke(self, token_id)
        if result:
            revoke_token_db(token_id)
            self._revocation_list.revoke(token_id, "manual")
            audit_log("TOKEN_REVOKE", "", token_id, "manual")
        return result

    import types
    cookie_dog_instance.create_session = types.MethodType(create_session_persistent, cookie_dog_instance)
    cookie_dog_instance.revoke_token = types.MethodType(revoke_token_persistent, cookie_dog_instance)
    return cookie_dog_instance
