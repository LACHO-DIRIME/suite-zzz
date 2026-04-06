import sqlite3, time, json
from pathlib import Path

DB_PATH = Path(__file__).parent.parent.parent / "RUNTIME/RUNNERS/$fri.CORPUS_NOTARIA_KALIL.MU-STORE.db"

class ScalarS:
    """Scalar S: métrica de salud notarial calculada desde el ledger local."""
    
    def __init__(self, db_path: Path = DB_PATH):
        self.db_path = db_path
        self._ensure_scalar_table()
    
    def _ensure_scalar_table(self):
        """Crea tabla scalar_s si no existe."""
        if not self.db_path.exists():
            return
        conn = sqlite3.connect(str(self.db_path))
        conn.execute("""CREATE TABLE IF NOT EXISTS scalar_s (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp REAL,
            value REAL,
            components TEXT,
            source TEXT DEFAULT 'local'
        )""")
        conn.commit()
        conn.close()
    
    def calculate(self) -> dict:
        """Calcula Scalar S desde el ledger. S = (verified/total)*100 si hay datos, else 0."""
        if not self.db_path.exists():
            return {"s": 0.0, "status": "NO_LEDGER", "source": "local"}
        conn = sqlite3.connect(str(self.db_path))
        total = conn.execute("SELECT COUNT(*) FROM transactions").fetchone()[0]
        verified = conn.execute("SELECT COUNT(*) FROM transactions WHERE verified=1").fetchone()[0]
        by_type = conn.execute("SELECT type, COUNT(*) FROM transactions GROUP BY type").fetchall()
        conn.close()
        s_value = round((verified / total * 100) if total > 0 else 0.0, 2)
        components = {"total": total, "verified": verified, "by_type": dict(by_type)}
        self._persist(s_value, components)
        return {"s": s_value, "components": components, "timestamp": time.time(), "source": "local_sqlite", "status": "OK"}
    
    def _persist(self, value: float, components: dict):
        """Persiste el Scalar S calculado."""
        try:
            conn = sqlite3.connect(str(self.db_path))
            conn.execute("INSERT INTO scalar_s (timestamp, value, components, source) VALUES (?,?,?,?)",
                         (time.time(), value, json.dumps(components), "local"))
            conn.commit()
            conn.close()
        except Exception:
            pass  # persist es best-effort
    
    def history(self, limit: int = 10) -> list:
        """Retorna historial de Scalar S."""
        if not self.db_path.exists():
            return []
        conn = sqlite3.connect(str(self.db_path))
        rows = conn.execute("SELECT timestamp, value, components FROM scalar_s ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
        conn.close()
        return [{"ts": r[0], "s": r[1], "components": json.loads(r[2])} for r in rows]
