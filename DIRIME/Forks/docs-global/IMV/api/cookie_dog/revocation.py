"""
IMV/cookie_dog/revocation.py — sec. 8.21-8.35
Revocation list soberana. stdlib-only.
"""
import hashlib, time
from typing import Set, List, Dict

class RevocationList:
    """
    Lista negra de tokens revocados.
    In-memory con snapshot opcional a persistence.
    Alias: REVLIST_CKKDG
    """
    def __init__(self):
        self._revoked: Set[str] = set()
        self._reasons: Dict[str, str] = {}
        self._ts: Dict[str, float] = {}

    def revoke(self, token_id: str, reason: str = "manual") -> bool:
        if token_id in self._revoked:
            return False  # ya estaba revocado
        self._revoked.add(token_id)
        self._reasons[token_id] = reason
        self._ts[token_id] = time.time()
        return True

    def is_revoked(self, token_id: str) -> bool:
        return token_id in self._revoked

    def bulk_revoke(self, token_ids: List[str], reason: str = "bulk") -> int:
        count = 0
        for tid in token_ids:
            if self.revoke(tid, reason):
                count += 1
        return count

    def revoke_by_session(self, session_id: str, tokens: List[str], reason: str = "session_close") -> int:
        """Revoca todos los tokens de una sesión."""
        return self.bulk_revoke(tokens, f"{reason}:{session_id}")

    def get_revoked_count(self) -> int:
        return len(self._revoked)

    def snapshot(self) -> List[dict]:
        return [
            {"token_id": tid, "reason": self._reasons[tid], "ts": self._ts[tid]}
            for tid in sorted(self._revoked)
        ]

    def status(self) -> dict:
        return {
            "component": "REVOCATION_LIST",
            "alias": "REVLIST_CKKDG",
            "total_revoked": len(self._revoked),
        }


def make_revocation_fingerprint(token_id: str, session_id: str, ts: float) -> str:
    """Fingerprint único para audit trail. sec. 8.33."""
    raw = f"{token_id}:{session_id}:{ts:.3f}"
    return hashlib.sha256(raw.encode()).hexdigest()[:24]
