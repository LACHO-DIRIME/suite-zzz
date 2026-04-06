"""
IMV/db/scalar_repo.py
Repositorio para scalar_metrics en Supabase/mock.
Bajo RAM: sin ORM, sin modelos pesados.
"""
import time
from db.supabase_client import get_client

async def save_scalar(s_value: float, source: str = "imv") -> dict:
    """Guarda métrica S en Supabase (o mock)."""
    client = get_client()
    return await client.insert("scalar_metrics", {
        "s": s_value,
        "source": source,
        "ts": time.time(),
    })

async def get_recent_scalars(limit: int = 10) -> list:
    """Últimas N métricas S."""
    client = get_client()
    return await client.select("scalar_metrics", limit=limit)

async def health_db() -> dict:
    """Health de la conexión DB."""
    client = get_client()
    return await client.health()
