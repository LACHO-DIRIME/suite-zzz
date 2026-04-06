# Scheduler.door$fri.py
# SCHEDULER SOBERANO · $fri H62+H63 · Ajuste + Consumación
# Energía: revisión final · cristalización semanal · WU del ciclo
# [term] :: activo

import sqlite3
from pathlib import Path
from datetime import datetime

BASE = Path(__file__).parent
DB = BASE / "$fri.march.2026.db"

SCHEDULE_FRI = [
    ("06:00", "ZIP_OPEN",    "FEED_0600 · revisar semana · #rise",           "high"),
    ("07:00", "REVIEW",      "BALLPAPER revisión semanal · estado_semana()", "high"),
    ("08:30", "STACKING_W",  "cristales semana · H63 consumación",           "high"),
    ("09:00", "CHECK",       "python3 main.py --stats · S semana final",     "medium"),
    ("11:00", "KALIL_REV",   "10197216NR SCHED_REVIEW · 10197216TNDL consolidación",    "medium"),
    ("12:00", "ZIPPER_NOON", "TARDANZA DELIBERADA · pausa soberana",        "high"),
    ("13:00", "AFTERNOON",   "DOOR AFTERNOON · WU semana materializable",   "high"),
    ("15:00", "BALLPAPER",   "BALLPAPER semanal · dashboard metrics",       "high"),
    ("17:00", "GIT_SYNC",    "github_sync.sh · commit soberano semanal",    "high"),
    ("17:45", "CIERRE_SEM",  "macro_cierre semana · H63 → H64 ciclo nuevo", "high"),
    ("18:00", "ZIP_CLOSE",   "BOT_NET fin semana · $sat prep",              "high"),
]

HEXAGRAMA = "H62+H63"
DIA = "$fri"

def crear_db():
    conn = sqlite3.connect(DB)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS sessions (
            id INTEGER PRIMARY KEY,
            fecha TEXT,
            dia TEXT,
            hexagrama TEXT,
            scalar_s REAL,
            tx_count INTEGER,
            notas TEXT
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY,
            dia TEXT,
            task TEXT,
            status TEXT,
            priority TEXT
        )
    """)
    conn.commit(); conn.close()

def registrar_sesion(scalar_s: float, tx_count: int, notas: str = ""):
    """Registrar sesión en base de datos local (sin git, funcionalidad prioritaria)."""
    conn = sqlite3.connect(DB)
    conn.execute(
        "INSERT OR IGNORE INTO sessions "
        "(fecha, dia, hexagrama, scalar_s, tx_count, notas) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (datetime.now().isoformat(), DIA, HEXAGRAMA, scalar_s, tx_count, notas)
    )
    conn.commit(); conn.close()
    print(f"✅ Sesión {DIA} registrada · S={scalar_s} · TX={tx_count}")

def ejecutar_macro_theater(macro_name: str, dry_run: bool = False):
    """Ejecuta macro de theater usando theater_runner."""
    import sys
    import subprocess
    from pathlib import Path
    
    # Paths correctos para imports
    tools_path = Path(__file__).parent.parent.parent.parent / "tools"
    imv_path = Path(__file__).parent.parent.parent / "IMV"
    
    try:
        # Importar theater_runner directamente
        theater_runner_path = tools_path / "theater_runner.py"
        if not theater_runner_path.exists():
            return {"error": f"theater_runner.py no encontrado en {theater_runner_path}"}
        
        # Ejecutar theater_runner como subprocess
        cmd = [
            "python3", "-c", f"""
import sys
sys.path.insert(0, '{str(tools_path)}')
sys.path.insert(0, '{str(imv_path)}')

from theater_runner import execute_macro
import json

result = execute_macro('{macro_name}', '{str(Path(__file__).parent.parent / "THEATER" / "rational_day.theater")}', {dry_run})
print(json.dumps(result))
"""
        ]
        
        proc = subprocess.run(
            cmd, 
            capture_output=True, 
            text=True, 
            timeout=120,
            cwd=str(imv_path.parent)
        )
        
        if proc.returncode != 0:
            return {"error": f"Error ejecutando theater_runner: {proc.stderr}"}
        
        # Parse resultado JSON
        try:
            # Extraer solo la parte JSON del output
            output_lines = proc.stdout.strip().split('\n')
            json_line = None
            for line in reversed(output_lines):
                if line.strip().startswith('{') and line.strip().endswith('}'):
                    json_line = line.strip()
                    break
            
            if json_line:
                resultado = eval(json_line)
            else:
                return {"error": f"No se encontró JSON en output: {proc.stdout}"}
        except Exception as e:
            return {"error": f"Error parseando resultado: {e} - Output: {proc.stdout}"}
        
        if "error" in resultado:
            print(f"⚠ Error en macro {macro_name}: {resultado['error']}")
            return resultado
        
        total = resultado.get("total", 0)
        results = resultado.get("results", [])
        ok_count = sum(1 for r in results if r.get("status") == "ok")
        
        print(f"✅ Macro {macro_name} ejecutada: {ok_count}/{total} comandos exitosos")
        
        # Mostrar resultados detallados
        for result in results:
            status = result.get("status", "unknown")
            cmd_name = result.get("cmd", "unknown")
            output = result.get("output", "")
            print(f"   [{status.upper()}] {cmd_name}: {output[:60]}")
        
        return resultado
        
    except Exception as e:
        error_msg = f"Error ejecutando macro {macro_name}: {e}"
        print(f"⚠ {error_msg}")
        return {"error": error_msg}

def mostrar_schedule():
    print(f"\n{'='*52}")
    print(f"SCHEDULER {DIA} · {HEXAGRAMA} · Ajuste + Consumación")
    print(f"{'='*52}")
    now = datetime.now().strftime("%H:%M")
    for hora, nombre, desc, prio in SCHEDULE_FRI:
        status = "✓" if hora <= now else " "
        print(f"{status} {hora} {nombre:12} {prio:7} · {desc}")
        
        # Ejecutar macros automáticamente según hora
        if hora == now and nombre in ["AFTERNOON", "BALLPAPER", "CIERRE_SEM"]:
            macro_map = {
                "AFTERNOON": "macro_temprano",
                "BALLPAPER": "macro_tarde", 
                "CIERRE_SEM": "macro_cierre"
            }
            if nombre in macro_map:
                print(f"\n🔄 EJECUTANDO {macro_map[nombre].upper()}:")
                ejecutar_macro_theater(macro_map[nombre])
    
    print(f"{'='*52}")

if __name__ == "__main__":
    crear_db()
    mostrar_schedule()
