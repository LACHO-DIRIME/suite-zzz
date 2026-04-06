"""
IMV/db/supabase_client.py
Cliente Supabase liviano: httpx directo, sin supabase-py.
Bajo RAM: singleton + timeout corto + mock mode si no hay credenciales.

Uso:
    from IMV.db.supabase_client import get_client
    client = get_client()          # singleton
    rows = await client.select("scalar_metrics", limit=5)
"""
import os, json
from typing import Optional, List, Dict, Any

_CLIENT_SINGLETON = None

def get_client() -> "SupabaseClientLite":
    global _CLIENT_SINGLETON
    if _CLIENT_SINGLETON is None:
        _CLIENT_SINGLETON = SupabaseClientLite()
    return _CLIENT_SINGLETON

def reset_client():
    """Solo para tests — permite cambiar URL/key."""
    global _CLIENT_SINGLETON
    _CLIENT_SINGLETON = None

class SupabaseClientLite:
    """
    Cliente REST Supabase sin supabase-py.
    - Mock mode automático si SUPABASE_URL no configurada.
    - Timeout: 5s para no bloquear en antiX con red lenta.
    - Sin connection pool global — httpx.AsyncClient por request.
    """
    def __init__(self):
        self.url = os.getenv("SUPABASE_URL", "").rstrip("/")
        self.anon_key = os.getenv("SUPABASE_ANON_KEY", "")
        self.service_key = os.getenv("SUPABASE_SERVICE_KEY", "")
        self.mock = not bool(self.url and self.anon_key)
        self.timeout = 5.0
        self._mock_store: Dict[str, List[dict]] = {}

    @property
    def headers(self) -> dict:
        return {
            "apikey": self.anon_key,
            "Authorization": f"Bearer {self.anon_key}",
            "Content-Type": "application/json",
            "Prefer": "return=representation",
        }

    def _headers_service(self) -> dict:
        h = self.headers.copy()
        if self.service_key:
            h["Authorization"] = f"Bearer {self.service_key}"
        return h

    async def select(self, table: str, columns: str = "*",
                     filters: dict = None, limit: int = 50) -> List[dict]:
        if self.mock:
            return self._mock_select(table, filters, limit)
        import httpx
        params = {"select": columns, "limit": limit}
        if filters:
            params.update(filters)
        async with httpx.AsyncClient(timeout=self.timeout) as c:
            r = await c.get(f"{self.url}/rest/v1/{table}", headers=self.headers, params=params)
            r.raise_for_status()
            return r.json()

    async def insert(self, table: str, data: dict) -> Optional[dict]:
        if self.mock:
            return self._mock_insert(table, data)
        import httpx
        async with httpx.AsyncClient(timeout=self.timeout) as c:
            r = await c.post(f"{self.url}/rest/v1/{table}",
                             headers=self.headers, content=json.dumps(data))
            r.raise_for_status()
            result = r.json()
            return result[0] if isinstance(result, list) else result

    async def upsert(self, table: str, data: dict, on_conflict: str = "id") -> Optional[dict]:
        if self.mock:
            return self._mock_insert(table, data)
        import httpx
        headers = {**self.headers, "Prefer": f"resolution=merge-duplicates,return=representation"}
        async with httpx.AsyncClient(timeout=self.timeout) as c:
            r = await c.post(f"{self.url}/rest/v1/{table}",
                             headers=headers, content=json.dumps(data))
            r.raise_for_status()
            result = r.json()
            return result[0] if isinstance(result, list) else result

    async def health(self) -> dict:
        if self.mock:
            return {"status": "mock", "mode": "no_credentials"}
        import httpx
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as c:
                r = await c.get(f"{self.url}/rest/v1/", headers=self.headers)
            return {"status": "ok" if r.status_code < 400 else "error",
                    "http_status": r.status_code}
        except Exception as e:
            return {"status": "error", "detail": str(e)[:80]}

    # --- Mock store (RAM) ---
    def _mock_select(self, table: str, filters: dict = None, limit: int = 50) -> List[dict]:
        rows = self._mock_store.get(table, [])
        return rows[:limit]

    def _mock_insert(self, table: str, data: dict) -> dict:
        if table not in self._mock_store:
            self._mock_store[table] = []
        import time
        row = {**data, "id": f"mock_{len(self._mock_store[table])+1:04d}", "_ts": time.time()}
        self._mock_store[table].append(row)
        return row

    def status(self) -> dict:
        return {
            "component": "SUPABASE_LITE",
            "mode": "mock" if self.mock else "production",
            "url": self.url[:40] + "..." if len(self.url) > 40 else self.url,
            "tables_mock": list(self._mock_store.keys()),
        }
