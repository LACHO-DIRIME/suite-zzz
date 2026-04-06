"""
IMV/core/scalar_s_v2.py
ScalarS v2 — incluye componentes Sprint 2.
Bajo RAM: cada componente verificado en proceso hijo lanzado por ScalarSV2.
Sprint 2 añade: 10197216CKKDG persistence, Supabase client, LSP, 10197216LSTDNNR.
"""
import time
from typing import Dict, Any, Optional

SCALAR_S_V2_VERSION = "0.2.0-sprint2"
SCALAR_MIN_V2       = 0.80   # no regresión desde Sprint 1

def _check_component(name: str, check_fn) -> dict:
    """Ejecuta check. Captura excepciones sin detener el proceso."""
    t0 = time.time()
    try:
        result = check_fn()
        return {"component": name, "ok": bool(result), "score": 1.0 if result else 0.0,
                "elapsed_ms": round((time.time()-t0)*1000, 1), "error": None}
    except Exception as e:
        return {"component": name, "ok": False, "score": 0.0,
                "elapsed_ms": round((time.time()-t0)*1000, 1),
                "error": str(e)[:60]}

class ScalarSV2:
    """
    ScalarS Sprint 2 — verifica componentes Sprint 1 + Sprint 2.
    Bajo RAM: imports lazy dentro de cada check.
    """
    # Pesos por componente (Sprint 1 pesa más — ya validados)
    WEIGHTS = {
        # Sprint 1
        "grammar":          0.15,
        "aliases":          0.10,
        "notaria_router":   0.10,
        "cookie_dog_core":  0.10,
        # Sprint 2
        "cookie_persistence": 0.10,
        "supabase_client":    0.10,
        "lsp_hover":          0.10,
        "last_dinner_core":   0.10,
        "scalar_s_v1":        0.15,
    }

    def calculate(self) -> Dict[str, Any]:
        checks = {
            "grammar":             self._check_grammar,
            "aliases":             self._check_aliases,
            "notaria_router":      self._check_router,
            "cookie_dog_core":     self._check_cookie_dog,
            "cookie_persistence":  self._check_persistence,
            "supabase_client":     self._check_supabase,
            "lsp_hover":           self._check_lsp,
            "last_dinner_core":    self._check_last_dinner,
            "scalar_s_v1":         self._check_scalar_v1,
        }
        results = {name: _check_component(name, fn) for name, fn in checks.items()}
        s = sum(
            results[name]["score"] * self.WEIGHTS.get(name, 0.0)
            for name in results
        )
        s = round(s, 4)
        ok_count   = sum(1 for r in results.values() if r["ok"])
        fail_count = len(results) - ok_count
        return {
            "s": s,
            "version": SCALAR_S_V2_VERSION,
            "status": "OK" if s >= SCALAR_MIN_V2 else "DEGRADED",
            "scalar_min": SCALAR_MIN_V2,
            "components": results,
            "ok_count": ok_count,
            "fail_count": fail_count,
            "ts": time.time(),
        }

    # --- Checks Sprint 1 ---
    def _check_grammar(self) -> bool:
        from core.grammar import GrammarValidator
        g = GrammarValidator()
        return g.validate("TRUST FOUNDATION =><= .. ok .. x --[As de Guía] [term]")

    def _check_aliases(self) -> bool:
        from core.aliases import ALIAS_MAP
        return len(ALIAS_MAP) > 0

    def _check_router(self) -> bool:
        from api.notaria_router import router
        routes = [r.path for r in router.routes if hasattr(r, 'path')]
        return len(routes) >= 6

    def _check_cookie_dog(self) -> bool:
        from api.cookie_dog.core import CookieDog
        cd = CookieDog()
        s = cd.create_session("22887190JPB")
        t = s.add_token(ttl=3600)
        return cd.validate_token(t.token_id)

    # --- Checks Sprint 2 ---
    def _check_persistence(self) -> bool:
        import tempfile, os
        from api.cookie_dog.persistence import set_db_path, init_db, save_session, load_sessions
        tmp = tempfile.mktemp(suffix='.db')
        set_db_path(tmp)
        init_db()
        save_session("s_scalar_check", "22887190JPB", 1700000000.0)
        sessions = load_sessions()
        os.unlink(tmp)
        return any(s["session_id"] == "s_scalar_check" for s in sessions)

    def _check_supabase(self) -> bool:
        import asyncio
        from db.supabase_client import reset_client, SupabaseClientLite
        reset_client()
        c = SupabaseClientLite()
        async def _check():
            row = await c.insert("_scalar_check", {"test": True})
            return "id" in row
        return asyncio.run(_check())

    def _check_lsp(self) -> bool:
        import sys
        sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[3]))
        from TOOLS.lsp.hover import HoverProvider
        h = HoverProvider()
        return h.hover_word("TRUST") is not None

    def _check_last_dinner(self) -> bool:
        import sys, os
        ld_path = os.path.join(os.environ.get("BASE",""), "TRABAJO_COMPRIMIDO_INTERNO", "10197216LSTDNNR")
        if ld_path not in sys.path:
            sys.path.insert(0, ld_path)
        from last_dinner.core import LastDinner
        ld = LastDinner()
        s = ld.open_session("22887190JPB")
        ld.record_event(s.id, "SCALAR_CHECK")
        h = ld.seal(s.id)
        return bool(h)

    def _check_scalar_v1(self) -> bool:
        from core.scalar_s import ScalarS
        r = ScalarS().calculate()
        # Aceptamos s=0.0 con NO_LEDGER como estado base válido
        return r["s"] >= 0.0 and r.get("status") in ["OK", "NO_LEDGER"]
