"""
LAST_DINNER Sessions Module - Sprint 5 Session 2

Task S5-S2-29: Widget LAST_DINNER sessions
Rastrea y muestra las últimas sesiones de usuario/productividad.
"""

import sqlite3
import time
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Optional


class LastDinnerTracker:
    """
    Tracker de sesiones de usuario/productividad.
    
    Gestiona sesiones de trabajo, productividad y actividad
    del usuario en el sistema.
    """
    
    def __init__(self, db_path: Optional[Path] = None):
        """Inicializar tracker."""
        self.db_path = db_path or Path("data/last_dinner.db")
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_database()
    
    def _init_database(self) -> None:
        """Inicializar SQLite para LAST_DINNER."""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp REAL,
                duration_seconds INTEGER,
                session_type TEXT,
                activity_summary TEXT,
                productivity_score INTEGER,
                tasks_completed INTEGER,
                notes TEXT
            )
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_sessions_timestamp 
            ON sessions(timestamp DESC)
        """)
        
        conn.commit()
        conn.close()
    
    def start_session(self, session_type: str = "work", notes: str = "") -> int:
        """
        Iniciar nueva sesión.
        
        Args:
            session_type: Tipo de sesión (work, break, meeting, etc)
            notes: Notas opcionales
            
        Returns:
            ID de la sesión creada
        """
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        
        cursor.execute(
            """INSERT INTO sessions 
               (timestamp, duration_seconds, session_type, activity_summary, 
                productivity_score, tasks_completed, notes)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (time.time(), 0, session_type, "", 0, 0, notes)
        )
        
        session_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return session_id
    
    def end_session(self, session_id: int, duration_seconds: int, 
                    tasks_completed: int = 0, productivity_score: int = 0,
                    activity_summary: str = "") -> bool:
        """
        Finalizar sesión.
        
        Args:
            session_id: ID de sesión a finalizar
            duration_seconds: Duración en segundos
            tasks_completed: Tareas completadas
            productivity_score: Score 0-100
            activity_summary: Resumen de actividad
            
        Returns:
            True si se actualizó correctamente
        """
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            
            cursor.execute(
                """UPDATE sessions 
                   SET duration_seconds = ?,
                       tasks_completed = ?,
                       productivity_score = ?,
                       activity_summary = ?
                   WHERE id = ?""",
                (duration_seconds, tasks_completed, productivity_score, 
                 activity_summary, session_id)
            )
            
            conn.commit()
            conn.close()
            return True
            
        except Exception as e:
            print(f"Error ending session: {e}")
            return False
    
    def get_recent_sessions(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Obtener sesiones recientes.
        
        Args:
            limit: Número máximo de sesiones
            
        Returns:
            Lista de sesiones ordenadas por timestamp
        """
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        
        cursor.execute(
            """SELECT id, timestamp, duration_seconds, session_type, 
                      activity_summary, productivity_score, tasks_completed, notes
               FROM sessions
               ORDER BY timestamp DESC
               LIMIT ?""",
            (limit,)
        )
        
        rows = cursor.fetchall()
        conn.close()
        
        sessions = []
        for row in rows:
            timestamp = row[1]
            dt = datetime.fromtimestamp(timestamp)
            
            sessions.append({
                "id": row[0],
                "timestamp": timestamp,
                "datetime": dt.strftime("%Y-%m-%d %H:%M"),
                "duration_seconds": row[2],
                "duration_formatted": self._format_duration(row[2]),
                "session_type": row[3],
                "activity_summary": row[4],
                "productivity_score": row[5],
                "tasks_completed": row[6],
                "notes": row[7]
            })
        
        return sessions
    
    def get_daily_stats(self) -> Dict[str, Any]:
        """
        Obtener estadísticas del día actual.
        
        Returns:
            Dict con estadísticas del día
        """
        today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        today_timestamp = today_start.timestamp()
        
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        
        cursor.execute(
            """SELECT 
                   COUNT(*) as session_count,
                   SUM(duration_seconds) as total_duration,
                   SUM(tasks_completed) as total_tasks,
                   AVG(productivity_score) as avg_productivity
               FROM sessions
               WHERE timestamp >= ?""",
            (today_timestamp,)
        )
        
        row = cursor.fetchone()
        conn.close()
        
        return {
            "session_count": row[0] or 0,
            "total_duration_seconds": row[1] or 0,
            "total_duration_formatted": self._format_duration(row[1] or 0),
            "tasks_completed": row[2] or 0,
            "avg_productivity": round(row[3] or 0, 1),
            "date": today_start.strftime("%Y-%m-%d")
        }
    
    def _format_duration(self, seconds: int) -> str:
        """Formatear duración en formato legible."""
        if seconds < 60:
            return f"{seconds}s"
        elif seconds < 3600:
            minutes = seconds // 60
            return f"{minutes}m"
        else:
            hours = seconds // 3600
            minutes = (seconds % 3600) // 60
            return f"{hours}h {minutes}m"
    
    def get_session_summary(self) -> Dict[str, Any]:
        """Obtener resumen completo de sesiones."""
        recent = self.get_recent_sessions(limit=5)
        daily = self.get_daily_stats()
        
        return {
            "recent_sessions": recent,
            "daily_stats": daily,
            "timestamp": time.time()
        }


# Instancia global
def get_last_dinner_tracker() -> LastDinnerTracker:
    """Factory para obtener instancia global."""
    return LastDinnerTracker()


if __name__ == "__main__":
    print("🍽️ LAST_DINNER Sessions - SUITE SOBERANA")
    print("=" * 50)
    
    tracker = get_last_dinner_tracker()
    
    # Iniciar sesión de prueba
    print("\nIniciando sesión de prueba...")
    session_id = tracker.start_session("work", "Sesión de desarrollo")
    print(f"Session ID: {session_id}")
    
    # Simular actividad
    import time as time_module
    time_module.sleep(2)
    
    # Finalizar sesión
    tracker.end_session(
        session_id=session_id,
        duration_seconds=120,
        tasks_completed=3,
        productivity_score=85,
        activity_summary="Desarrollo dashboard y tests"
    )
    print("Sesión finalizada.")
    
    # Obtener resumen
    summary = tracker.get_session_summary()
    print(f"\nSesiones recientes: {len(summary['recent_sessions'])}")
    print(f"Tareas hoy: {summary['daily_stats']['tasks_completed']}")
    print(f"Productividad promedio: {summary['daily_stats']['avg_productivity']}")
    
    print("\n✅ LAST_DINNER Tracker listo")
