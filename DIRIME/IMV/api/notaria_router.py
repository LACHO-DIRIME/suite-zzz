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
        from IMV.api.mock_db import get_mock_db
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
        from IMV.api.mock_db import get_mock_db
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
        from IMV.api.mock_db import get_mock_db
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

@router.get("/archivo")
async def get_notaria_archivo():
    """Endpoint del archivo notarial con scalar_s real."""
    from IMV.core.samu import get_scalar_s
    from IMV.core.ledger import export_notaria_report
    
    scalar_s_real = get_scalar_s()
    
    try:
        report_data = export_notaria_report()
    except Exception as e:
        report_data = {"error": str(e), "fallback": True}
    
    return {
        "scalar_s": scalar_s_real,
        "timestamp": time.time(),
        "status": "OK",
        "report": report_data,
        "source": "samu_core",
        "message": "MÉTRICAS REALES - scalar_s implementado",
        "impact": "export_notaria_report calidad · métricas reales"
    }

@router.get("/scalar-s")
async def get_scalar_s():
    """Obtiene métrica Scalar S actual del sistema."""
    from IMV.core.scalar_s import ScalarS
    return ScalarS().calculate()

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
        from IMV.api.mock_db import get_mock_db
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
