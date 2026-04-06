from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import hashlib, time, json, sqlite3, os
from pathlib import Path

router = APIRouter(prefix="/api/notaria", tags=["notaria"])

DB_PATH = Path(__file__).parent.parent.parent / "RUNTIME/RUNNERS/$fri.CORPUS_NOTARIA_KALIL.MU-STORE.db"

class DocumentoInput(BaseModel):
    contenido: str
    tipo: str = "DOCUMENTO"
    autor: str = ""

class SelloInput(BaseModel):
    doc_id: str
    metadata: dict = {}

class InmutabilizaInput(BaseModel):
    doc_id: str
    razon: str = ""

def _get_conn():
    """Intenta conectar a la base de datos real, fallback a mock si no está disponible"""
    db_path = DB_PATH
    # Try exact match first
    if not db_path.exists():
        # Try finding any NOTARIA db file
        parent_dir = db_path.parent
        for file in parent_dir.glob('*NOTARIA*.db'):
            if file.name.endswith('.db'):
                db_path = file
                break
        else:
            # Fallback a mock mode
            return None
    
    try:
        return sqlite3.connect(str(db_path))
    except sqlite3.Error:
        return None

def _hash_contenido(texto: str) -> str:
    return hashlib.sha256(texto.encode()).hexdigest()

@router.post("/certifica")
async def certifica(doc: DocumentoInput):
    """Certifica un documento: genera hash, registra en ledger, retorna certificado."""
    conn = _get_conn()
    
    if conn:
        # Modo real con base de datos
        doc_id = f"CERT-{int(time.time()*1000)}"
        hash_val = _hash_contenido(doc.contenido)
        ts = time.time()
        data = json.dumps({"contenido_hash": hash_val, "tipo": doc.tipo, "autor": doc.autor})
        try:
            conn.execute(
                "INSERT INTO transactions (id, type, timestamp, data, hash, verified) VALUES (?,?,?,?,?,?)",
                (doc_id, "CERTIFICA", ts, data, hash_val, True)
            )
            conn.commit()
        finally:
            conn.close()
        return {"doc_id": doc_id, "hash": hash_val, "timestamp": ts, "status": "CERTIFICADO", "n4_drone": "ledger.record() OK"}
    else:
        # Modo mock cuando no hay base de datos
        from api.mock_db import get_mock_db
        mock_db = get_mock_db()
        transaction = mock_db.certifica_documento(doc.contenido, doc.tipo, doc.autor)
        
        return {
            "doc_id": transaction.id,
            "hash": transaction.hash,
            "timestamp": transaction.timestamp,
            "status": "CERTIFICADO",
            "n4_drone": "mock.record() OK",
            "mode": "mock"
        }

@router.post("/sella")
async def sella(inp: SelloInput):
    """Sella un documento ya certificado: agrega timestamp notarial inmutable."""
    conn = _get_conn()
    
    if conn:
        # Modo real con base de datos
        sello_id = f"SELLO-{int(time.time()*1000)}"
        ts = time.time()
        data = json.dumps({"doc_id": inp.doc_id, "metadata": inp.metadata, "sello_ts": ts})
        hash_val = _hash_contenido(data)
        try:
            row = conn.execute("SELECT id FROM transactions WHERE id=?", (inp.doc_id,)).fetchone()
            if not row:
                raise HTTPException(status_code=404, detail=f"doc_id {inp.doc_id} no encontrado en ledger")
            conn.execute(
                "INSERT INTO transactions (id, type, timestamp, data, hash, verified) VALUES (?,?,?,?,?,?)",
                (sello_id, "SELLA", ts, data, hash_val, True)
            )
            conn.commit()
        finally:
            conn.close()
        return {"sello_id": sello_id, "doc_id": inp.doc_id, "timestamp": ts, "status": "SELLADO", "hash_sello": hash_val}
    else:
        # Modo mock cuando no hay base de datos
        from api.mock_db import get_mock_db
        mock_db = get_mock_db()
        transaction = mock_db.sella_documento(inp.doc_id, inp.metadata)
        
        if not transaction:
            raise HTTPException(status_code=404, detail=f"doc_id {inp.doc_id} no encontrado en mock ledger")
        
        return {
            "sello_id": transaction.id,
            "doc_id": inp.doc_id,
            "timestamp": transaction.timestamp,
            "status": "SELLADO",
            "hash_sello": transaction.hash,
            "mode": "mock"
        }

@router.post("/inmutabiliza")
async def inmutabiliza(inp: InmutabilizaInput):
    """Marca un documento como inmutable en el ledger (flag final)."""
    conn = _get_conn()
    
    if conn:
        # Modo real con base de datos
        ts = time.time()
        data = json.dumps({"doc_id": inp.doc_id, "razon": inp.razon, "inmutabilizado_ts": ts})
        hash_val = _hash_contenido(data)
        inmut_id = f"INMUT-{int(time.time()*1000)}"
        try:
            row = conn.execute("SELECT id FROM transactions WHERE id=?", (inp.doc_id,)).fetchone()
            if not row:
                raise HTTPException(status_code=404, detail=f"doc_id {inp.doc_id} no encontrado")
            conn.execute(
                "INSERT INTO transactions (id, type, timestamp, data, hash, verified) VALUES (?,?,?,?,?,?)",
                (inmut_id, "INMUTABILIZA", ts, data, hash_val, True)
            )
            conn.commit()
        finally:
            conn.close()
        return {"inmut_id": inmut_id, "doc_id": inp.doc_id, "timestamp": ts, "status": "INMUTABLE", "ledger_sealed": True}
    else:
        # Modo mock cuando no hay base de datos
        from api.mock_db import get_mock_db
        mock_db = get_mock_db()
        transaction = mock_db.inmutabiliza_documento(inp.doc_id, inp.razon)
        
        if not transaction:
            raise HTTPException(status_code=404, detail=f"doc_id {inp.doc_id} no encontrado en mock ledger")
        
        return {
            "inmut_id": transaction.id,
            "doc_id": inp.doc_id,
            "timestamp": transaction.timestamp,
            "status": "INMUTABLE",
            "ledger_sealed": True,
            "mode": "mock"
        }

@router.get("/scalar-s")
async def get_scalar_s():
    """Obtiene métrica Scalar S actual del sistema."""
    from core.scalar_s import ScalarS
    scalar = ScalarS().calculate()
    from db.scalar_repo import save_scalar
    import asyncio
    try:
        asyncio.ensure_future(save_scalar(scalar["s"], "api_call"))
    except Exception:
        pass  # No bloquear si DB no disponible
    return scalar

@router.get("/status/{doc_id}")
async def status(doc_id: str):
    """Consulta el historial notarial de un documento."""
    conn = _get_conn()
    
    if conn:
        # Modo real con base de datos
        rows = conn.execute(
            "SELECT id, type, timestamp, hash, verified FROM transactions WHERE id=? OR data LIKE ?",
            (doc_id, f'%"{doc_id}"%')
        ).fetchall()
        conn.close()
        return {"doc_id": doc_id, "eventos": [{"id":r[0],"tipo":r[1],"ts":r[2],"hash":r[3],"verificado":r[4]} for r in rows]}
    else:
        # Modo mock cuando no hay base de datos
        from api.mock_db import get_mock_db
        mock_db = get_mock_db()
        transactions = mock_db.find_related_transactions(doc_id)
        
        eventos = []
        for tx in transactions:
            eventos.append({
                "id": tx.id,
                "tipo": tx.type,
                "ts": tx.timestamp,
                "hash": tx.hash,
                "verificado": tx.verified
            })
        
        return {"doc_id": doc_id, "eventos": eventos, "mode": "mock"}

@router.get("/archivo")
async def get_archivo_status():
    """Retorna estado completo del sistema notarial con scalar_s real."""
    from core.scalar_s import ScalarS
    scalar_result = ScalarS().calculate()
    conn = _get_conn()
    doc_count = 0
    tx_count = 0
    if conn:
        try:
            doc_count = conn.execute(
                "SELECT COUNT(*) FROM transactions WHERE type='CERTIFICA'"
            ).fetchone()[0]
            tx_count = conn.execute(
                "SELECT COUNT(*) FROM transactions"
            ).fetchone()[0]
        finally:
            conn.close()
    # Axes analysis
    try:
        import sys as _sys
        _sys.path.insert(0, "/media/Personal/ESPACIO_LACHO/suite01-04-26-10-05/TRABAJO_COMPRIMIDO_INTERNO/LANG_DESIGN_IDE_v0.1.0")
        from TOOLS.axes.axes_runner import AxesRunner
        axes_result = AxesRunner().run(
            f"TRUST scalar={scalar_result['s']} SAMU GATE WORK tx={tx_count}"
        )
        axes_score = axes_result.get("aggregate_score", 0.0)
    except Exception:
        axes_score = None
    return {
        "scalar_s": scalar_result["s"],
        "axes_score": axes_score,
        "status": scalar_result.get("status", "OK"),
        "source": scalar_result.get("source", "local"),
        "documentos_certificados": doc_count,
        "tx_total": tx_count,
        "timestamp": scalar_result.get("timestamp", 0),
        "components": scalar_result.get("components", {}),
        "sistema": "10197210DRM",
        "version": "0.5.0"
    }

@router.get("/export")
async def export_notaria_report():
    """Exporta reporte completo de operaciones notariales."""
    from core.scalar_s import ScalarS
    import datetime
    scalar = ScalarS().calculate()
    conn = _get_conn()
    transactions = []
    if conn:
        try:
            rows = conn.execute(
                "SELECT id, type, timestamp, hash, verified FROM transactions ORDER BY timestamp DESC LIMIT 100"
            ).fetchall()
            transactions = [
                {"id": r[0], "type": r[1], "timestamp": r[2],
                 "hash": r[3][:16] + "...", "verified": bool(r[4])}
                for r in rows
            ]
        finally:
            conn.close()
    return {
        "report_timestamp": datetime.datetime.utcnow().isoformat(),
        "sistema": "10197210DRM",
        "version": "0.5.0",
        "scalar_s": scalar["s"],
        "scalar_status": scalar.get("status", "OK"),
        "total_transactions": len(transactions),
        "transactions": transactions,
        "components": scalar.get("components", {}),
    }


@router.get("/health/deep")
async def health_deep():
    """Health check profundo: DB, scalar, routes."""
    from core.scalar_s import ScalarS
    import datetime
    scalar = ScalarS().calculate()
    db_ok = _get_conn() is not None
    routes = len([r for r in __import__('api.notaria_router', fromlist=['router']).router.routes])
    return {
        "status": "ok" if db_ok else "degraded",
        "timestamp": datetime.datetime.utcnow().isoformat(),
        "scalar_s": scalar["s"],
        "db_connected": db_ok,
        "db_mode": "real" if db_ok else "mock",
        "routes_registered": routes,
        "sistema": "10197210DRM",
        "version": "0.5.0",
    }

# 10197216CKKDG endpoints
from .cookie_dog import CookieDog

_cd_instance = CookieDog()

@router.post("/api/notaria/cookie/session")
async def cookie_create_session(user_alias: str = "anonymous"):
    session = _cd_instance.create_session(user_alias)
    token = session.add_token()
    return {"session_id": session.session_id, "token_id": token.token_id, "expires_at": token.expires_at}

@router.get("/api/notaria/cookie/status")
async def cookie_status():
    return _cd_instance.status()

@router.get("/api/notaria/cookie/validate/{token_id}")
async def cookie_validate(token_id: str):
    valid = _cd_instance.validate_token(token_id)
    return {"token_id": token_id, "valid": valid}

# --- DB health endpoint (Sprint 2) ---
@router.get("/db/health")
async def db_health():
    """Estado de la conexión Supabase (mock o real)."""
    from db.scalar_repo import health_db
    return await health_db()

@router.get("/scalar-s/history")
async def scalar_s_history(limit: int = 10):
    """Historial de métricas Scalar S."""
    from db.scalar_repo import get_recent_scalars
    rows = await get_recent_scalars(min(limit, 50))
    return {"count": len(rows), "metrics": rows}

@router.get("/audit/recent")
async def audit_recent(limit: int = 20):
    """Últimas N entradas del audit log."""
    from db.audit_repo import get_recent_audit
    rows = await get_recent_audit(min(limit, 100))
    return {"count": len(rows), "entries": rows}

# --- 10197216LSTDNNR endpoint (Sprint 2) ---
_ld_instance = None
def _get_ld():
    global _ld_instance
    if _ld_instance is None:
        import sys, os
        ld_path = os.path.join(os.environ.get("BASE", ""), "TRABAJO_COMPRIMIDO_INTERNO", "10197216LSTDNNR")
        if ld_path not in sys.path:
            sys.path.insert(0, ld_path)
        from last_dinner.core import LastDinner
        _ld_instance = LastDinner()
    return _ld_instance

@router.get("/last-dinner/status")
async def last_dinner_status():
    """Estado del protocolo 10197216LSTDNNR."""
    try:
        return _get_ld().status()
    except Exception as e:
        return {"component": "LSDNR_SOBERANO", "error": str(e)[:80]}

@router.post("/last-dinner/session")
async def last_dinner_open_session(user_alias: str = "22887190JPB"):
    """Abre sesión 10197216LSTDNNR."""
    ld = _get_ld()
    session = ld.open_session(user_alias)
    return session.to_dict()

@router.post("/last-dinner/seal/{session_id}")
async def last_dinner_seal(session_id: str):
    """Sella una sesión 10197216LSTDNNR."""
    ld = _get_ld()
    seal_hash = ld.seal(session_id)
    if seal_hash is None:
        return {"error": "session not found or already sealed"}
    return {"session_id": session_id, "seal_hash": seal_hash[:20] + "..."}
