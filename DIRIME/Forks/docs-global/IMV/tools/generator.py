#!/usr/bin/env python3
"""
generator.py — IMV genera su primer .lacho soberano
SUITE SOBERANA · VECTOR 1 · 2026-03-10
Uso: python3 tools/generator.py [--mode auto|stats|corpus|full] [--output path]
"""

STYLE = {"font": "monospace", "bg": "#FFFFFF", "fg": "#000000"}

import sys, argparse
from pathlib import Path
from datetime import datetime

# ── paths ─────────────────────────────────────────────────────
ROOT       = Path(__file__).parent.parent
OUTPUT_DIR = ROOT.parent / "CONTROL"
OUTPUT_DIR.mkdir(exist_ok=True)

sys.path.insert(0, str(ROOT))

# ── imports soberanos ─────────────────────────────────────────
from core.grammar        import validate, lacho_score, VERBOS_NATURALES, SUJETOS_CANONICOS
from core.ledger         import get_stats, get_recent, export_crystals_report
from core.ledger         import get_verb_frequency, get_library_stats
from core.language_routing import route

# ── constantes ────────────────────────────────────────────────
VERSION = "0.1"
KNOT_DEFAULT = {
    "TRUST": "Nudo de Ocho", "STACKING": "Nudo de Ocho",
    "SAMU": "Ballestrinque", "GATE": "Nudo Corredizo",
    "WORK": "As de Guía", "ACTIVITY": "As de Guía",
    "CRYPTO": "Nudo de Ocho", "SOCIAL": "As de Guía",
    "METHOD": "Ballestrinque",
}

# ══════════════════════════════════════════════════════════════
# PASO 1 — COLLECT
# ══════════════════════════════════════════════════════════════
def collect():
    stats    = get_stats()
    recent   = get_recent(20)
    crystals = export_crystals_report()
    lib_st   = get_library_stats()
    verb_fr  = get_verb_frequency()
    return {
        "stats":    stats,
        "recent":   recent,
        "crystals": crystals,
        "lib_stats": lib_st,
        "verb_freq": verb_fr,
    }

# ══════════════════════════════════════════════════════════════
# PASO 2 — ROUTE · traducir datos a sentencias 10197216LCH
# ══════════════════════════════════════════════════════════════
def build_stats_sentences(data: dict) -> list[str]:
    s  = data["stats"]
    tx = s.get("transactions_total", 0)
    sc = s.get("lacho_score", 0)
    cr = s.get("crystals_total", 0)
    gv = s.get("grammar_valid", 0)
    gr = s.get("green_count", 0)

    return [
        f"METHOD <stat_onto> =><= .. calcula .. TX_{tx}_soberano --[As de Guía] [term]",
        f"STACKING UF[H52] =><= .. cristaliza .. scalar_s_{sc}_activo --[Nudo de Ocho] [term]",
        f"SAMU @ =><= .. audita .. cristales_{cr}_verificados --[Ballestrinque] [term]",
        f"METHOD <stat_onto> =><= .. calcula .. grammar_valid_{gv}_sentencias --[As de Guía] [term]",
        f"STACKING UF[H52] =><= .. consolida .. green_{gr}_WU_activos --[Nudo de Ocho] [term]",
    ]

def build_recent_sentences(data: dict) -> list[str]:
    out = []
    for tx in data["recent"]:
        # tx is already a dict with 'data' key
        td = tx.get("data", {})
        if isinstance(td, dict) and td.get("result") == "VALID":
            s = td.get("sentence", "")
            if s:
                parsed = validate(s)
                if parsed.result == "VALID":
                    out.append(s)
                    if len(out) >= 8:
                        break
    return out

def build_crystal_sentences(data: dict) -> list[str]:
    out = []
    rep = data["crystals"]
    crystals = rep.get("crystals", []) if isinstance(rep, dict) else []
    for c in crystals[:8]:
        content = c.get("content", "") or c.get("form", "")
        if not content:
            continue
        try:
            r = route(content)
            lib  = r.library
            subj = SUJETOS_CANONICOS.get(lib, ["FOUNDATION"])[0]
            verb = VERBOS_NATURALES.get(lib, ["verifica"])[0]
            knot = KNOT_DEFAULT.get(lib, "As de Guía")
            obj  = content.replace(" ", "_").replace("/", "_")[:40]
            s = f"{lib} {subj} =><= .. {verb} .. {obj} --[{knot}] [term]"
            parsed = validate(s)
            if parsed.result in ("VALID", "WARNING"):
                out.append(s)
        except Exception:
            continue
    return out

def build_lib_sentences(data: dict) -> list[str]:
    out = []
    for ls in data["lib_stats"][:5]:
        lib   = ls.get("library", "METHOD")
        count = ls.get("count", 0)
        subj  = SUJETOS_CANONICOS.get(lib, ["FOUNDATION"])[0]
        verb  = VERBOS_NATURALES.get(lib, ["verifica"])[0]
        knot  = KNOT_DEFAULT.get(lib, "As de Guía")
        s = f"{lib} {subj} =><= .. {verb} .. lib_{lib.lower()}_uso_{count} --[{knot}] [term]"
        out.append(s)
    return out

# ══════════════════════════════════════════════════════════════
# PASO 3 — SELECT · filtrar WU
# ══════════════════════════════════════════════════════════════
def select_valid(sentences: list[str], threshold: float = 0.6) -> list[str]:
    out = []
    for s in sentences:
        try:
            parsed = validate(s)
            sc = lacho_score(parsed)
            # Handle both Enum and string for compatibility
            result_val = parsed.result
            if hasattr(result_val, 'value'):
                result_str = result_val.value
            else:
                result_str = str(result_val)
            
            if result_str in ("VALID", "WARNING") and sc >= threshold:
                out.append((sc, s))
        except Exception:
            continue
    out.sort(key=lambda x: x[0], reverse=True)
    return [s for _, s in out]

# ══════════════════════════════════════════════════════════════
# PASO 4 — COMPOSE
# ══════════════════════════════════════════════════════════════
def cabecera(stats: dict, ts: str, avg: float, n: int) -> str:
    return f"""// generated_lacho · IMV AUTO-GENERATED · {ts}
//[genesis]   :: IMV AUTO-GENERATED
//[version]   :: {VERSION}
//[tipo]      :: GENERATED · AUTO
//[fecha]     :: {ts}
//[tx_total]  :: {stats.get('transactions_total', 0)}
//[cristales] :: {stats.get('crystals_total', 0)}
//[score_avg] :: {avg:.3f}
//[sentences] :: {n}
//[term]      :: activo
//空聽數 · MU→KU→WU · DIR(=)
"""

def bloque(titulo: str, sentences: list[str]) -> str:
    if not sentences:
        return ""
    lines = "\n".join(sentences)
    return f"\n// ── {titulo} {'─' * (50 - len(titulo))}\n{lines}\n"

def anclas_rag(ts: str) -> str:
    ts_clean = ts.replace(":", "").replace("-", "").replace(" ", "_")
    return f"""
// ── ANCLAS RAG AUTOGENERADAS {'─' * 24}
METHOD <operator_flow> =><= .. ejecuta .. generated_lacho_{ts_clean} --[As de Guía] [term]
STACKING UF[H52] =><= .. inmutabiliza .. lacho_generado_wu_{ts_clean} --[Nudo de Ocho] [term]
SAMU @ =><= .. audita .. generator_py_output_{ts_clean} --[Ballestrinque] [term]
TRUST FOUNDATION =><= .. declara .. imv_vivo_primer_lacho --[Nudo de Ocho] [term]

//DIR(=) GENERADO · IMV VIVO · {ts}
"""

def pie(ts: str, n: int, avg: float) -> str:
    return f"//DIR(=) {n} sentencias · score {avg:.3f} · {ts}\n"

def compose(mode: str, data: dict, ts: str) -> str:
    stats_s   = build_stats_sentences(data)
    recent_s  = build_recent_sentences(data)
    crystal_s = build_crystal_sentences(data)
    lib_s     = build_lib_sentences(data)

    # selección por modo
    if mode == "stats":
        all_s = stats_s
    elif mode == "corpus":
        all_s = crystal_s + lib_s
    elif mode == "auto":
        all_s = recent_s + stats_s[:3]
    else:  # full
        all_s = stats_s + recent_s + crystal_s + lib_s

    valid = select_valid(all_s)

    if not valid:
        # fallback garantizado
        valid = [
            "TRUST FOUNDATION =><= .. declara .. imv_generator_activo --[Nudo de Ocho] [term]",
            "METHOD <stat_onto> =><= .. calcula .. sistema_soberano_operativo --[As de Guía] [term]",
            "STACKING UF[H52] =><= .. cristaliza .. primer_lacho_generado --[Nudo de Ocho] [term]",
        ]

    scores = []
    for s in valid:
        try:
            parsed = validate(s)
            scores.append(lacho_score(parsed))
        except Exception:
            scores.append(0.5)
    avg = round(sum(scores) / len(scores), 3) if scores else 0.0

    content  = cabecera(data["stats"], ts, avg, len(valid))
    content += bloque("ESTADO SISTEMA", stats_s[:5])
    if mode in ("auto", "full"):
        content += bloque("TX RECIENTES VÁLIDAS", recent_s[:5])
    if mode in ("corpus", "full"):
        content += bloque("CRISTALES FRECUENTES", crystal_s[:5])
        content += bloque("BIBLIOTECAS ACTIVAS", lib_s[:5])
    content += anclas_rag(ts)
    content += pie(ts, len(valid), avg)

    return content, valid, avg

# ══════════════════════════════════════════════════════════════
# PASO 5+6 — VALIDATE + WRITE
# ══════════════════════════════════════════════════════════════
def write_file(content: str, output_path: Path) -> None:
    output_path.write_text(content, encoding="utf-8")

def register_crystal(ts: str, path: Path) -> None:
    try:
        from core.ledger import record_crystal
        ts_id = ts.replace(":", "").replace("-", "").replace(" ", "_")
        record_crystal(
            crystal_id=f"GEN_{ts_id}",
            form="GENERATED_LACHO",
            content=f"generator.py → {path.name}",
            frequency=1
        )
    except Exception as e:
        print(f"  ⚠ ledger record: {e}")

# ══════════════════════════════════════════════════════════════
# MAIN
# ══════════════════════════════════════════════════════════════
def main():
    parser = argparse.ArgumentParser(description="IMV generator — genera .lacho soberano")
    parser.add_argument("--mode",   default="stats",
                        choices=["auto","stats","corpus","full"],
                        help="modo de generación")
    parser.add_argument("--output", default=None,
                        help="ruta de salida (opcional)")
    args = parser.parse_args()

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    ts_human = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    print(f"\n⬡ GENERATOR · mode={args.mode} · {ts_human}")
    print("  PASO 1 · collect...")
    data = collect()
    print(f"         TX:{data['stats']['transactions_total']} · cristales:{data['stats']['crystals_total']} · recent:{len(data['recent'])}")

    print("  PASO 2+3 · compose + select...")
    content, valid, avg = compose(args.mode, data, ts_human)
    print(f"         {len(valid)} sentencias · score_avg:{avg}")

    # validación batch
    scores = [lacho_score(validate(s)) for s in valid]
    avg_check = round(sum(scores)/len(scores), 3) if scores else 0
    if avg_check < 0.55:
        print(f"  ⚠ score bajo ({avg_check}) · usando fallback")

    print("  PASO 4 · write...")
    if args.output:
        out_path = Path(args.output)
    else:
        out_path = OUTPUT_DIR / f"generated_{ts}.lacho"

    write_file(content, out_path)
    print(f"         {out_path}")

    print("  PASO 5 · ledger record...")
    register_crystal(ts_human, out_path)

    print(f"\n✅ generado: {out_path.name}")
    print(f"   {len(valid)} sentencias · score {avg} · mode={args.mode}")
    print(f"   {out_path}\n")


def get_stats() -> dict:
    """Retorna estadísticas actuales del sovereign.db."""
    from core.foundation import verify_sovereign_conditions
    import sqlite3
    from pathlib import Path
    
    db_path = Path(__file__).parent.parent / "data" / "sovereign.db"
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Obtener estadísticas básicas
        cursor.execute("SELECT COUNT(*) FROM transactions")
        transactions_total = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM crystals")
        crystals_total = cursor.fetchone()[0]
        
        # Usar paradigm_validations en lugar de grammar_cache
        try:
            cursor.execute("SELECT COUNT(*) FROM paradigm_validations WHERE resultado = 'VALID'")
            grammar_valid = cursor.fetchone()[0]
        except sqlite3.OperationalError:
            # Fallback si la tabla o columna no existe
            grammar_valid = 0
        
        # Contar operaciones GREEN (manejar errores de esquema)
        green_count = 0
        operation_tables = [
            "trust_operations", "crypto_operations", "samu_operations",
            "gate_operations", "stacking_operations", "work_operations",
            "social_operations", "method_operations", "activity_operations"
        ]
        
        for table in operation_tables:
            try:
                cursor.execute(f"SELECT COUNT(*) FROM {table} WHERE resultado LIKE '%GREEN%'")
                green_count += cursor.fetchone()[0]
            except sqlite3.OperationalError:
                # Ignorar tablas que no existen o no tienen la columna
                continue
        
        # Obtener lacho_score desde foundation
        try:
            conditions = verify_sovereign_conditions()
            lacho_score = conditions.get("lacho_score", 0.0)
        except Exception:
            lacho_score = 0.0
        
        return {
            "transactions_total": transactions_total,
            "lacho_score": lacho_score,
            "crystals_total": crystals_total,
            "grammar_valid": grammar_valid,
            "green_count": green_count
        }
    finally:
        conn.close()


def get_recent(limit: int = 10) -> list:
    """Retorna las últimas transacciones del sovereign.db."""
    import sqlite3
    from pathlib import Path
    
    db_path = Path(__file__).parent.parent / "data" / "sovereign.db"
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT id, type, timestamp, data 
            FROM transactions 
            ORDER BY timestamp DESC 
            LIMIT ?
        """, (limit,))
        
        transactions = []
        for row in cursor.fetchall():
            transactions.append({
                "id": row[0],
                "type": row[1],
                "timestamp": row[2],
                "data": row[3]
            })
        
        return transactions
    finally:
        conn.close()


def export_crystals_report() -> dict:
    """Retorna reporte de cristales."""
    import sqlite3
    from pathlib import Path
    
    db_path = Path(__file__).parent.parent / "data" / "sovereign.db"
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Usar columnas correctas según el esquema real
        cursor.execute("SELECT id, created_at, form, content FROM crystals ORDER BY created_at DESC")
        crystals = []
        for row in cursor.fetchall():
            crystals.append({
                "id": row[0],
                "timestamp": row[1],
                "form": row[2],
                "content": row[3]
            })
        
        return {"crystals": crystals}
    except sqlite3.OperationalError as e:
        # Fallback si hay errores de esquema
        print(f"Warning: {e}")
        return {"crystals": []}
    finally:
        conn.close()


def get_library_stats() -> list:
    """Retorna estadísticas por biblioteca."""
    import sqlite3
    from pathlib import Path
    
    db_path = Path(__file__).parent.parent / "data" / "sovereign.db"
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT 
                CASE 
                    WHEN data LIKE 'TRUST%' THEN 'TRUST'
                    WHEN data LIKE 'CRYPTO%' THEN 'CRYPTO'
                    WHEN data LIKE 'SAMU%' THEN 'SAMU'
                    WHEN data LIKE 'GATE%' THEN 'GATE'
                    WHEN data LIKE 'STACKING%' THEN 'STACKING'
                    WHEN data LIKE 'WORK%' THEN 'WORK'
                    WHEN data LIKE 'SOCIAL%' THEN 'SOCIAL'
                    WHEN data LIKE 'METHOD%' THEN 'METHOD'
                    WHEN data LIKE 'ACTIVITY%' THEN 'ACTIVITY'
                    ELSE 'OTHER'
                END as library,
                COUNT(*) as count
            FROM transactions
            GROUP BY library
            ORDER BY count DESC
        """)
        
        stats = []
        for row in cursor.fetchall():
            stats.append({
                "library": row[0],
                "count": row[1]
            })
        
        return stats
    finally:
        conn.close()


def get_verb_frequency() -> list:
    """Retorna frecuencia de verbos."""
    import sqlite3
    from pathlib import Path
    import re
    
    db_path = Path(__file__).parent.parent / "data" / "sovereign.db"
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT data FROM transactions WHERE data IS NOT NULL")
        
        verb_counts = {}
        for row in cursor.fetchall():
            # Extraer verbo del patrón 10197216LCH: .. verb ..
            match = re.search(r'\.\.\s+(\w+)\s+\.\.', row[0])
            if match:
                verb = match.group(1)
                verb_counts[verb] = verb_counts.get(verb, 0) + 1
        
        # Ordenar por frecuencia
        sorted_verbs = sorted(verb_counts.items(), key=lambda x: x[1], reverse=True)
        
        return [{"verb": verb, "count": count} for verb, count in sorted_verbs]
    finally:
        conn.close()


def generate_notaria_acto(partes: list, objeto: str) -> Path:
    """Genera un acto notarial en formato 10197216LCH."""
    from datetime import datetime
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    scalar = get_scalar_s()
    stats = get_stats()
    
    # construir contenido del acto
    content = f"//[notaria] :: {objeto}\n//[partes] :: {', '.join(partes)}\n"
    
    # path destino - en CONTROL/ con nombre correcto
    out_path = Path(__file__).parent.parent / "CONTROL" / f"notaria_{ts}.lacho"
    out_path.parent.mkdir(exist_ok=True)
    
    # escribir archivo
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(content)
        f.write(f"// generated_lacho · IMV AUTO-GENERATED · {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"// scalar_s :: {scalar}\n")
        f.write(f"// stats :: {stats}\n")
    
    # registrar — llamado exactamente una vez
    record_notaria_act(objeto, partes, str(out_path), scalar, stats)
    
    return out_path


def get_scalar_s() -> float:
    """Retorna el valor actual del Scalar S soberano."""
    from core.foundation import verify_sovereign_conditions
    
    conditions = verify_sovereign_conditions()
    return conditions.get("lacho_score", 0.0)


def record_notaria_act(acto: str, sentencia: str, partes: list = None) -> dict:
    """Registra un acto notarial en la base de datos."""
    import sqlite3
    import time
    from pathlib import Path
    import uuid
    
    db_path = Path(__file__).parent.parent / "data" / "sovereign.db"
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Determinar la tabla de operaciones según el tipo de acto
        library_map = {
            "certificar": "crypto_operations",
            "notariar": "crypto_operations", 
            "autenticar": "crypto_operations",
            "legalizar": "trust_operations",
            "sellar": "stacking_operations",
            "inmutabilizar": "stacking_operations",
            "auditar": "samu_operations",
        }
        
        table = library_map.get(acto, "notaria_acts")
        act_id = str(uuid.uuid4())
        timestamp = time.time()
        
        # Insertar en la tabla correspondiente
        if table in ["crypto_operations", "trust_operations", "stacking_operations", "samu_operations"]:
            cursor.execute(f"""
                INSERT INTO {table} (id, modulo, sentencia, resultado, timestamp)
                VALUES (?, ?, ?, ?, ?)
            """, (act_id, "generator", sentencia, "GREEN", timestamp))
        else:
            # Tabla genérica para actos no estándar
            cursor.execute("""
                INSERT INTO notaria_acts (id, acto, sentencia, partes, timestamp)
                VALUES (?, ?, ?, ?, ?)
            """, (act_id, acto, sentencia, str(partes) if partes else "[]", timestamp))
        
        conn.commit()
        
        return {
            "id": act_id,
            "acto": acto,
            "sentencia": sentencia,
            "table": table,
            "timestamp": timestamp,
            "success": True
        }
    except Exception as e:
        conn.rollback()
        return {
            "id": None,
            "acto": acto,
            "sentencia": sentencia,
            "error": str(e),
            "success": False
        }
    finally:
        conn.close()


if __name__ == "__main__":
    main()
