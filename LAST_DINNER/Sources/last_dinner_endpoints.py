"""
LAST_DINNER endpoints para agregar a notaria_router.py
"""
# --- LAST_DINNER endpoint (Sprint 2) ---
_ld_instance = None
def _get_ld():
    global _ld_instance
    if _ld_instance is None:
        import sys, os
        ld_path = os.path.join(os.environ.get("BASE", ""), "TRABAJO_COMPRIMIDO_INTERNO", "LAST_DINNER")
        if ld_path not in sys.path:
            sys.path.insert(0, ld_path)
        from last_dinner.core import LastDinner
        _ld_instance = LastDinner()
    return _ld_instance

@router.get("/last-dinner/status")
async def last_dinner_status():
    """Estado del protocolo LAST_DINNER."""
    try:
        return _get_ld().status()
    except Exception as e:
        return {"component": "LSDNR_SOBERANO", "error": str(e)[:80]}

@router.post("/last-dinner/session")
async def last_dinner_open_session(user_alias: str = "22887190JPB"):
    """Abre sesión LAST_DINNER."""
    ld = _get_ld()
    session = ld.open_session(user_alias)
    return session.to_dict()

@router.post("/last-dinner/seal/{session_id}")
async def last_dinner_seal(session_id: str):
    """Sella una sesión LAST_DINNER."""
    ld = _get_ld()
    seal_hash = ld.seal(session_id)
    if seal_hash is None:
        return {"error": "session not found or already sealed"}
    return {"session_id": session_id, "seal_hash": seal_hash[:20] + "..."}
