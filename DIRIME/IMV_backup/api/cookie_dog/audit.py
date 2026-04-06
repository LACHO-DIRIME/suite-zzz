"""
IMV/cookie_dog/audit.py — sec. 8.36-8.45
Audit trail soberano. stdlib-only.
Sin imports externos.
"""
import time, json
from dataclasses import dataclass, field
from typing import List, Optional
from enum import Enum

class AuditAction(str, Enum):
    SESSION_CREATE  = "SESSION_CREATE"
    SESSION_CLOSE   = "SESSION_CLOSE"
    TOKEN_CREATE    = "TOKEN_CREATE"
    TOKEN_VALIDATE  = "TOKEN_VALIDATE"
    TOKEN_REVOKE    = "TOKEN_REVOKE"
    TOKEN_EXPIRE    = "TOKEN_EXPIRE"
    BULK_REVOKE     = "BULK_REVOKE"
    SYSTEM_STATUS   = "SYSTEM_STATUS"

@dataclass
class AuditEntry:
    ts: float
    action: AuditAction
    session_id: str = ""
    token_id: str = ""
    user_alias: str = ""
    detail: str = ""
    ok: bool = True

    def to_dict(self) -> dict:
        return {
            "ts": self.ts,
            "action": self.action.value,
            "session_id": self.session_id,
            "token_id": self.token_id[:16] + "..." if len(self.token_id) > 16 else self.token_id,
            "user_alias": self.user_alias,
            "detail": self.detail,
            "ok": self.ok,
        }

class AuditTrail:
    """
    Buffer circular en RAM. Max 200 entradas.
    Para persistir usar persistence.audit_log().
    Alias: AUDIT_CKKDG
    """
    MAX_ENTRIES = 200

    def __init__(self):
        self._entries: List[AuditEntry] = []

    def record(self, action: AuditAction, session_id: str = "",
               token_id: str = "", user_alias: str = "",
               detail: str = "", ok: bool = True):
        entry = AuditEntry(
            ts=time.time(), action=action,
            session_id=session_id, token_id=token_id,
            user_alias=user_alias, detail=detail, ok=ok
        )
        self._entries.append(entry)
        # Buffer circular — evitar crecimiento ilimitado en RAM
        if len(self._entries) > self.MAX_ENTRIES:
            self._entries = self._entries[-self.MAX_ENTRIES:]
        return entry

    def tail(self, n: int = 20) -> List[dict]:
        return [e.to_dict() for e in self._entries[-n:]]

    def filter_by_action(self, action: AuditAction) -> List[dict]:
        return [e.to_dict() for e in self._entries if e.action == action]

    def count_by_action(self) -> dict:
        counts = {}
        for e in self._entries:
            key = e.action.value
            counts[key] = counts.get(key, 0) + 1
        return counts

    def failures(self) -> List[dict]:
        return [e.to_dict() for e in self._entries if not e.ok]

    def status(self) -> dict:
        return {
            "component": "AUDIT_TRAIL",
            "alias": "AUDIT_CKKDG",
            "total_entries": len(self._entries),
            "failures": len(self.failures()),
            "by_action": self.count_by_action(),
        }

    def to_jsonl(self) -> str:
        """Exporta como JSONL para persistencia posterior."""
        return "\n".join(json.dumps(e.to_dict()) for e in self._entries)
