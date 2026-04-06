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
        from .mock_db import get_mock_db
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
    """Sella un documento ya certificado: agrega timestamp notarial inmutable con SealOfSecrecy."""
    conn = _get_conn()
    
    # Integración con SealOfSecrecy para mayor seguridad
    try:
        from ..core.crypto_seats import SealOfSecrecy
        seal_of_secrecy = SealOfSecrecy()
        seal_of_secrecy.activate()
        crypto_seal = seal_of_secrecy.seal(inp.doc_id)
        crypto_seal_hash = crypto_seal.get("seal", "")
        crypto_timestamp = crypto_seal.get("timestamp", 0)
    except Exception:
        # Fallback si crypto no disponible
        crypto_seal_hash = ""
        crypto_timestamp = 0
    
    if conn:
        # Modo real con base de datos
        sello_id = f"SELLO-{int(time.time()*1000)}"
        ts = time.time()
        data = json.dumps({
            "doc_id": inp.doc_id, 
            "metadata": inp.metadata, 
            "sello_ts": ts,
            "crypto_seal": crypto_seal_hash,
            "crypto_timestamp": crypto_timestamp
        })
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
        return {
            "sello_id": sello_id, 
            "doc_id": inp.doc_id, 
            "timestamp": ts, 
            "status": "SELLADO", 
            "hash_sello": hash_val,
            "crypto_seal": crypto_seal_hash,
            "crypto_timestamp": crypto_timestamp,
            "seal_status": "crypto_enhanced" if crypto_seal_hash else "standard"
        }
    else:
        # Modo mock cuando no hay base de datos
        from .mock_db import get_mock_db
        mock_db = get_mock_db()
        transaction = mock_db.find_transaction(inp.doc_id)
        if not transaction:
            raise HTTPException(status_code=404, detail=f"doc_id {inp.doc_id} no encontrado en mock ledger")
        
        return {
            "sello_id": transaction.id,
            "doc_id": inp.doc_id,
            "timestamp": transaction.timestamp,
            "status": "SELLADO",
            "hash_sello": transaction.hash,
            "crypto_seal": crypto_seal_hash,
            "crypto_timestamp": crypto_timestamp,
            "seal_status": "crypto_enhanced" if crypto_seal_hash else "standard",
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
        from .mock_db import get_mock_db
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
        from .mock_db import get_mock_db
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
        from pathlib import Path
        # Detectar path relativo (subir 4 niveles desde IMV/api/ a DIRIME ACTUAL, luego a LANG_DESIGN_IDE)
        lang_ide_path = Path(__file__).parent.parent.parent.parent / "TRABAJO_COMPRIMIDO_INTERNO" / "LANG_DESIGN_IDE_v0.1.0"
        _sys.path.insert(0, str(lang_ide_path))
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
        "sistema": "DIRIME",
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
        "sistema": "DIRIME",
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
        "sistema": "DIRIME",
        "version": "0.5.0",
    }

# COOKIE_DOG endpoints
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

# --- SOCIAL_COMPONENTS Endpoints (Session 2) ---

@router.get("/social/status")
async def social_status():
    """Estado completo de componentes sociales."""
    try:
        from core.social_components import SocialComponentsRegistry
        registry = SocialComponentsRegistry.get()
        return registry.status_report()
    except Exception as e:
        return {"error": f"social_components_error: {str(e)[:80]}"}

@router.post("/social/scheduler/task")
async def social_scheduler_add_task(
    priority: int = 2,
    component: str = "test",
    action: str = "test_action",
    data: dict = {}
):
    """Agregar tarea a SOCIAL_SCHEDULER."""
    try:
        from core.social_components import SocialComponentsRegistry, Task
        registry = SocialComponentsRegistry.get()
        scheduler = registry.get_component("social_scheduler")
        
        if not scheduler:
            return {"error": "scheduler_not_available"}
        
        task = Task(
            id=f"task_{int(time.time()*1000)}",
            priority=priority,
            component=component,
            action=action,
            data=data,
            created_at=time.time(),
            scheduled_at=time.time()
        )
        
        success = scheduler.add_task(task)
        return {
            "success": success,
            "task_id": task.id,
            "pending_tasks": scheduler.get_scheduler_status()["pending_tasks"]
        }
    except Exception as e:
        return {"error": f"scheduler_error: {str(e)[:80]}"}

@router.get("/social/scheduler/next")
async def social_scheduler_next_task():
    """Obtener próxima tarea del scheduler."""
    try:
        from core.social_components import SocialComponentsRegistry
        registry = SocialComponentsRegistry.get()
        scheduler = registry.get_component("social_scheduler")
        
        if not scheduler:
            return {"error": "scheduler_not_available"}
        
        task = scheduler.get_next_task()
        if task:
            return {
                "task_id": task.id,
                "component": task.component,
                "action": task.action,
                "priority": task.priority,
                "scheduled_at": task.scheduled_at
            }
        else:
            return {"message": "no_pending_tasks"}
    except Exception as e:
        return {"error": f"scheduler_error: {str(e)[:80]}"}

@router.post("/social/masking/protect")
async def social_masking_protect(data: dict, protection_level: str = "standard"):
    """Proteger datos con SOCIAL_MASKING."""
    try:
        from core.social_components import SocialComponentsRegistry
        registry = SocialComponentsRegistry.get()
        masking = registry.get_component("social_masking")
        
        if not masking:
            return {"error": "masking_not_available"}
        
        protected = masking.protect_data(data, protection_level)
        return {
            "data_id": list(masking.protection_cache.keys())[-1] if masking.protection_cache else None,
            "masked_data": protected.masked_data,
            "protection_level": protected.protection_level,
            "created_at": protected.created_at
        }
    except Exception as e:
        return {"error": f"masking_error: {str(e)[:80]}"}

@router.post("/social/masking/reveal")
async def social_masking_reveal(data_id: str, access_level: str = "user"):
    """Revelar datos protegidos."""
    try:
        from core.social_components import SocialComponentsRegistry
        registry = SocialComponentsRegistry.get()
        masking = registry.get_component("social_masking")
        
        if not masking:
            return {"error": "masking_not_available"}
        
        revealed = masking.reveal_data(data_id, access_level)
        if revealed is not None:
            return {"revealed_data": revealed, "success": True}
        else:
            return {"error": "access_denied_or_not_found", "success": False}
    except Exception as e:
        return {"error": f"masking_error: {str(e)[:80]}"}

@router.post("/social/note/log")
async def social_note_log(component: str, level: str, message: str, data: dict = {}):
    """Registrar evento con SOCIAL_NOTE."""
    try:
        from core.social_components import SocialComponentsRegistry
        registry = SocialComponentsRegistry.get()
        note = registry.get_component("social_note")
        
        if not note:
            return {"error": "note_not_available"}
        
        success = note.log_event(component, level, message, data)
        status = note.get_note_status()
        return {
            "success": success,
            "total_logs": status["total_logs"],
            "buffer_size": status["buffer_size"]
        }
    except Exception as e:
        return {"error": f"note_error: {str(e)[:80]}"}

@router.get("/social/note/logs")
async def social_note_logs(component: str = None, level: str = None, limit: int = 50):
    """Obtener logs de SOCIAL_NOTE."""
    try:
        from core.social_components import SocialComponentsRegistry
        registry = SocialComponentsRegistry.get()
        note = registry.get_component("social_note")
        
        if not note:
            return {"error": "note_not_available"}
        
        logs = note.get_logs(component, level, limit)
        return {
            "logs": [
                {
                    "timestamp": log.timestamp,
                    "component": log.component,
                    "level": log.level,
                    "message": log.message,
                    "data": log.data
                }
                for log in logs
            ],
            "count": len(logs)
        }
    except Exception as e:
        return {"error": f"note_error: {str(e)[:80]}"}

@router.get("/social/relay")
async def social_relay(source: str = "system", target: str = "system", message: dict = {}):
    """Endpoint SOCIAL_RELAY para transmisión de mensajes."""
    try:
        # Implementación básica de relay
        relay_result = {
            "success": True,
            "source": source,
            "target": target,
            "message": message,
            "timestamp": time.time(),
            "relay_id": f"relay_{int(time.time()*1000)}"
        }
        
        # Log del relay con SOCIAL_NOTE
        from core.social_components import SocialComponentsRegistry
        registry = SocialComponentsRegistry.get()
        note = registry.get_component("social_note")
        if note:
            note.log_event("social_relay", "INFO", f"Relay {source}->{target}", relay_result)
        
        return relay_result
    except Exception as e:
        return {"error": f"relay_error: {str(e)[:80]}"}

@router.get("/social/agents")
async def social_agents_list():
    """Listar agentes cargados."""
    try:
        from core.agent_loader import AgentLoaderRegistry
        registry = AgentLoaderRegistry.get()
        loader = registry.get_loader()
        
        return loader.get_loader_status()
    except Exception as e:
        return {"error": f"agent_loader_error: {str(e)[:80]}"}

@router.post("/social/agents/{agent_id}/session")
async def social_agent_session(agent_id: str, user_alias: str = "anonymous"):
    """Crear sesión de agente."""
    try:
        from core.agent_loader import AgentLoaderRegistry
        registry = AgentLoaderRegistry.get()
        loader = registry.get_loader()
        
        # Cargar agente si no está cargado
        if agent_id not in loader.loaded_agents:
            if not loader.load_agent(agent_id):
                return {"error": "agent_load_failed"}
        
        # Crear sesión
        session_id = loader.create_session(agent_id, user_alias)
        if session_id:
            return {
                "session_id": session_id,
                "agent_id": agent_id,
                "user_alias": user_alias,
                "created_at": time.time()
            }
        else:
            return {"error": "session_creation_failed"}
    except Exception as e:
        return {"error": f"agent_session_error: {str(e)[:80]}"}

@router.post("/social/agents/{session_id}/execute")
async def social_agent_execute(session_id: str, operation: str, params: dict = {}):
    """Ejecutar operación de agente."""
    try:
        from core.agent_loader import AgentLoaderRegistry
        registry = AgentLoaderRegistry.get()
        last_dinner = registry.get_last_dinner()
        
        result = last_dinner.execute_agent_operation(session_id, operation, params)
        return result
    except Exception as e:
        return {"error": f"agent_execute_error: {str(e)[:80]}"}

@router.delete("/social/agents/{session_id}")
async def social_agent_close_session(session_id: str):
    """Cerrar sesión de agente."""
    try:
        from core.agent_loader import AgentLoaderRegistry
        registry = AgentLoaderRegistry.get()
        loader = registry.get_loader()
        
        success = loader.close_session(session_id)
        return {"success": success, "session_id": session_id}
    except Exception as e:
        return {"error": f"session_close_error: {str(e)[:80]}"}
