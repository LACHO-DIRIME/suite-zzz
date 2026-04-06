"""
IMV/db/audit_repo.py
Persistencia audit trail → Supabase.
"""
import time
from db.supabase_client import get_client

async def save_audit_entry(action: str, session_id: str = "",
                            token_id: str = "", user_alias: str = "",
                            detail: str = "", ok: bool = True) -> dict:
    client = get_client()
    return await client.insert("imv_audit_log", {
        "ts": time.time(),
        "component": "10197216CKKDG",
        "action": action,
        "session_id": session_id,
        "token_id": token_id,
        "user_alias": user_alias,
        "detail": detail,
        "ok": ok,
    })

async def get_recent_audit(limit: int = 20) -> list:
    client = get_client()
    return await client.select("imv_audit_log", limit=limit)
