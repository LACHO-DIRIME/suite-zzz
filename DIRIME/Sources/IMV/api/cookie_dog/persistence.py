"""
IMV/cookie_dog/persistence.py — sec. 8.11-8.20
sqlite3 stdlib-only. Bajo RAM: conexión abre, escribe, cierra.
"""
import sqlite3, json, time
from pathlib import Path
from typing import Optional, List

_DB_PATH = None

def set_db_path(path: str):
    global _DB_PATH
    _DB_PATH = path

def get_db_path() -> str:
    global _DB_PATH
    if _DB_PATH is None:
        _DB_PATH = str(Path(__file__).resolve().parents[3] / "cookie_dog.db")
    return _DB_PATH

def init_db():
    """Crea tablas si no existen. Conexión efímera."""
    conn = sqlite3.connect(get_db_path())
    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS cd_sessions (
                session_id TEXT PRIMARY KEY,
                user_alias TEXT NOT NULL,
                created_at REAL NOT NULL,
                active INTEGER DEFAULT 1,
                meta TEXT DEFAULT '{}'
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS cd_tokens (
                token_id TEXT PRIMARY KEY,
                session_id TEXT NOT NULL,
                created_at REAL NOT NULL,
                expires_at REAL NOT NULL,
                valid INTEGER DEFAULT 1,
                revoked_at REAL,
                FOREIGN KEY(session_id) REFERENCES cd_sessions(session_id)
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS cd_audit (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ts REAL NOT NULL,
                action TEXT NOT NULL,
                session_id TEXT,
                token_id TEXT,
                detail TEXT DEFAULT ''
            )
        """)
        conn.commit()
    finally:
        conn.close()

def save_session(session_id: str, user_alias: str, created_at: float, active: bool = True):
    conn = sqlite3.connect(get_db_path())
    try:
        conn.execute(
            "INSERT OR REPLACE INTO cd_sessions(session_id,user_alias,created_at,active) VALUES(?,?,?,?)",
            (session_id, user_alias, created_at, 1 if active else 0)
        )
        conn.commit()
    finally:
        conn.close()

def save_token(token_id: str, session_id: str, created_at: float, expires_at: float):
    conn = sqlite3.connect(get_db_path())
    try:
        conn.execute(
            "INSERT OR REPLACE INTO cd_tokens(token_id,session_id,created_at,expires_at,valid) VALUES(?,?,?,?,1)",
            (token_id, session_id, created_at, expires_at)
        )
        conn.commit()
    finally:
        conn.close()

def revoke_token_db(token_id: str) -> bool:
    conn = sqlite3.connect(get_db_path())
    try:
        cur = conn.execute(
            "UPDATE cd_tokens SET valid=0, revoked_at=? WHERE token_id=?",
            (time.time(), token_id)
        )
        conn.commit()
        return cur.rowcount > 0
    finally:
        conn.close()

def load_sessions() -> List[dict]:
    conn = sqlite3.connect(get_db_path())
    try:
        rows = conn.execute("SELECT session_id, user_alias, created_at, active FROM cd_sessions").fetchall()
        return [{"session_id": r[0], "user_alias": r[1], "created_at": r[2], "active": bool(r[3])} for r in rows]
    finally:
        conn.close()

def load_tokens_for_session(session_id: str) -> List[dict]:
    conn = sqlite3.connect(get_db_path())
    try:
        rows = conn.execute(
            "SELECT token_id, created_at, expires_at, valid FROM cd_tokens WHERE session_id=?",
            (session_id,)
        ).fetchall()
        return [{"token_id": r[0], "created_at": r[1], "expires_at": r[2], "valid": bool(r[3])} for r in rows]
    finally:
        conn.close()

def audit_log(action: str, session_id: str = "", token_id: str = "", detail: str = ""):
    conn = sqlite3.connect(get_db_path())
    try:
        conn.execute(
            "INSERT INTO cd_audit(ts, action, session_id, token_id, detail) VALUES(?,?,?,?,?)",
            (time.time(), action, session_id, token_id, detail)
        )
        conn.commit()
    finally:
        conn.close()

def get_audit_tail(n: int = 20) -> List[dict]:
    conn = sqlite3.connect(get_db_path())
    try:
        rows = conn.execute(
            "SELECT ts, action, session_id, token_id, detail FROM cd_audit ORDER BY id DESC LIMIT ?",
            (n,)
        ).fetchall()
        return [{"ts": r[0], "action": r[1], "session_id": r[2], "token_id": r[3], "detail": r[4]} for r in rows]
    finally:
        conn.close()
