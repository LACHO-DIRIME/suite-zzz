# social_components.py — LOW_RAM compatible
# SOCIAL_COMPONENTS — 8 componentes de relación social
# Session 2 Sprint 4 Implementation

from __future__ import annotations
from pathlib import Path
import sqlite3
import time
import json
import hashlib
import gc
from enum import Enum
from typing import Optional, Dict, Any, List
from dataclasses import dataclass
from datetime import datetime, timedelta
import threading


# ── Estados de Componentes Sociales ───────────────────────────────────
class SocialComponentStatus(Enum):
    """Estados base para todos los componentes sociales."""
    ACTIVE = "active"
    INACTIVE = "inactive"
    BUSY = "busy"
    ERROR = "error"
    MAINTENANCE = "maintenance"


class SchedulerStatus(Enum):
    """Estados específicos de SOCIAL_SCHEDULER."""
    SCHEDULER_ORGANIZING = "organizing"
    SCHEDULER_COORDINATING = "coordinating"
    SCHEDULER_SYNCING = "syncing"
    SCHEDULER_READY = "ready"
    SCHEDULER_CONFLICT = "conflict"


class MaskingStatus(Enum):
    """Estados específicos de SOCIAL_MASKING."""
    MASKING_PROTECTING = "protecting"
    MASKING_REVEALING = "revealing"
    MASKING_CONTEXTUALIZING = "contextualizing"
    MASKING_SECURE = "secure"
    MASKING_COMPROMISED = "compromised"


class NoteStatus(Enum):
    """Estados específicos de SOCIAL_NOTE."""
    NOTE_REGISTERING = "registering"
    NOTE_ACCUMULATING = "accumulating"
    NOTE_RETRIEVING = "retrieving"
    NOTE_READY = "ready"
    NOTE_FULL = "full"


# ── Data Classes ───────────────────────────────────────────────────────
@dataclass
class Task:
    """Tarea para SOCIAL_SCHEDULER."""
    id: str
    priority: int  # 1 = alta, 2 = media, 3 = baja
    component: str
    action: str
    data: Dict[str, Any]
    created_at: float
    scheduled_at: float
    expires_at: Optional[float] = None
    dependencies: List[str] = None
    
    def __post_init__(self):
        if self.dependencies is None:
            self.dependencies = []


@dataclass
class ProtectedData:
    """Datos protegidos por SOCIAL_MASKING."""
    original_data: Dict[str, Any]
    masked_data: Dict[str, Any]
    protection_level: str
    access_required: str
    created_at: float
    expires_at: Optional[float] = None


@dataclass
class LogEntry:
    """Entrada de log para SOCIAL_NOTE."""
    timestamp: float
    component: str
    level: str  # INFO, WARNING, ERROR, DEBUG
    message: str
    data: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.data is None:
            self.data = {}


# ── Clase Base SocialComponent ────────────────────────────────────────
class SocialComponent:
    """
    Base class para componentes sociales LOW_RAM.
    Proporciona funcionalidad común para todos los componentes sociales.
    """
    
    def __init__(self, component_id: str, component_type: str = "base"):
        self.component_id = component_id
        self.component_type = component_type
        self.status = SocialComponentStatus.INACTIVE
        self.created_at = time.time()
        self.last_activity = self.created_at
        self.metadata: Dict[str, Any] = {}
        self.db_path = Path("DIRIME ACTUAL/RUNTIME/social_components.db")
        self._lock = threading.Lock()
        
    def activate(self) -> bool:
        """Activar componente."""
        try:
            with self._lock:
                self.status = SocialComponentStatus.ACTIVE
                self.last_activity = time.time()
                self._ensure_database()
                gc.collect()
                return True
        except Exception:
            self.status = SocialComponentStatus.ERROR
            return False
    
    def deactivate(self) -> bool:
        """Desactivar componente."""
        with self._lock:
            self.status = SocialComponentStatus.INACTIVE
            self.last_activity = time.time()
            gc.collect()
            return True
    
    def _ensure_database(self) -> None:
        """Asegurar que la base de datos existe."""
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(str(self.db_path)) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS social_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp REAL NOT NULL,
                    component TEXT NOT NULL,
                    level TEXT NOT NULL,
                    message TEXT NOT NULL,
                    data TEXT
                )
            """)
            conn.commit()
    
    def get_status_report(self) -> Dict[str, Any]:
        """Retornar reporte de estado del componente."""
        return {
            "component_id": self.component_id,
            "component_type": self.component_type,
            "status": self.status.value,
            "created_at": self.created_at,
            "last_activity": self.last_activity,
            "metadata": self.metadata.copy()
        }


# ── SOCIAL_SCHEDULER ───────────────────────────────────────────────────
class SocialScheduler(SocialComponent):
    """
    Implementación de SOCIAL_SCHEDULER - organización temporal de tareas.
    LOW_RAM: polling simple sobre SQLite, sin eventos pesados.
    """
    
    def __init__(self):
        super().__init__("social_scheduler", "scheduler")
        self.scheduler_status = SchedulerStatus.SCHEDULER_READY
        self.max_pending_tasks = 1000  # LOW_RAM limit
        self.polling_interval = 1.0  # 1 segundo
        self._running = False
        
    def _ensure_database(self) -> None:
        """Asegurar tabla de tareas."""
        super()._ensure_database()
        with sqlite3.connect(str(self.db_path)) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS scheduler_tasks (
                    id TEXT PRIMARY KEY,
                    priority INTEGER NOT NULL,
                    component TEXT NOT NULL,
                    action TEXT NOT NULL,
                    data TEXT NOT NULL,
                    created_at REAL NOT NULL,
                    scheduled_at REAL NOT NULL,
                    expires_at REAL,
                    status TEXT DEFAULT 'pending',
                    dependencies TEXT
                )
            """)
            conn.execute("CREATE INDEX IF NOT EXISTS idx_priority ON scheduler_tasks(priority, scheduled_at)")
            conn.commit()
    
    def add_task(self, task: Task) -> bool:
        """Agregar tarea al scheduler."""
        try:
            with self._lock:
                # Verificar límite LOW_RAM
                if self._get_pending_count() >= self.max_pending_tasks:
                    return False
                
                with sqlite3.connect(str(self.db_path)) as conn:
                    conn.execute("""
                        INSERT INTO scheduler_tasks 
                        (id, priority, component, action, data, created_at, scheduled_at, expires_at, dependencies)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        task.id,
                        task.priority,
                        task.component,
                        task.action,
                        json.dumps(task.data),
                        task.created_at,
                        task.scheduled_at,
                        task.expires_at,
                        json.dumps(task.dependencies)
                    ))
                    conn.commit()
                
                self.last_activity = time.time()
                return True
        except Exception:
            return False
    
    def get_next_task(self) -> Optional[Task]:
        """Obtener próxima tarea a ejecutar."""
        try:
            with sqlite3.connect(str(self.db_path)) as conn:
                cursor = conn.execute("""
                    SELECT id, priority, component, action, data, created_at, scheduled_at, expires_at, dependencies
                    FROM scheduler_tasks 
                    WHERE status = 'pending' 
                    AND scheduled_at <= ?
                    AND (expires_at IS NULL OR expires_at > ?)
                    ORDER BY priority ASC, scheduled_at ASC
                    LIMIT 1
                """, (time.time(), time.time()))
                
                row = cursor.fetchone()
                if row:
                    return Task(
                        id=row[0],
                        priority=row[1],
                        component=row[2],
                        action=row[3],
                        data=json.loads(row[4]),
                        created_at=row[5],
                        scheduled_at=row[6],
                        expires_at=row[7],
                        dependencies=json.loads(row[8]) if row[8] else []
                    )
        except Exception:
            pass
        return None
    
    def complete_task(self, task_id: str, success: bool = True) -> bool:
        """Marcar tarea como completada."""
        try:
            with sqlite3.connect(str(self.db_path)) as conn:
                status = 'completed' if success else 'failed'
                conn.execute("""
                    UPDATE scheduler_tasks 
                    SET status = ? 
                    WHERE id = ?
                """, (status, task_id))
                conn.commit()
            return True
        except Exception:
            return False
    
    def _get_pending_count(self) -> int:
        """Contar tareas pendientes."""
        try:
            with sqlite3.connect(str(self.db_path)) as conn:
                cursor = conn.execute("""
                    SELECT COUNT(*) FROM scheduler_tasks 
                    WHERE status = 'pending'
                """)
                return cursor.fetchone()[0]
        except Exception:
            return 0
    
    def cleanup_expired_tasks(self) -> int:
        """Limpiar tareas expiradas."""
        try:
            with sqlite3.connect(str(self.db_path)) as conn:
                cursor = conn.execute("""
                    DELETE FROM scheduler_tasks 
                    WHERE expires_at IS NOT NULL 
                    AND expires_at <= ?
                """, (time.time(),))
                conn.commit()
                return cursor.rowcount
        except Exception:
            return 0
    
    def get_scheduler_status(self) -> Dict[str, Any]:
        """Obtener estado completo del scheduler."""
        pending = self._get_pending_count()
        return {
            "scheduler_status": self.scheduler_status.value,
            "pending_tasks": pending,
            "max_pending": self.max_pending_tasks,
            "polling_interval": self.polling_interval,
            "running": self._running,
            "database_path": str(self.db_path)
        }


# ── SOCIAL_MASKING ────────────────────────────────────────────────────
class SocialMasking(SocialComponent):
    """
    Implementación de SOCIAL_MASKING - protección por enmascaramiento.
    LOW_RAM: cache LRU simple, máscaras básicas.
    """
    
    def __init__(self):
        super().__init__("social_masking", "masking")
        self.masking_status = MaskingStatus.MASKING_SECURE
        self.protection_cache: Dict[str, ProtectedData] = {}
        self.max_cache_size = 100  # LOW_RAM limit
        
    def _ensure_database(self) -> None:
        """Asegurar tabla de datos protegidos."""
        super()._ensure_database()
        with sqlite3.connect(str(self.db_path)) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS protected_data (
                    id TEXT PRIMARY KEY,
                    original_data TEXT NOT NULL,
                    masked_data TEXT NOT NULL,
                    protection_level TEXT NOT NULL,
                    access_required TEXT NOT NULL,
                    created_at REAL NOT NULL,
                    expires_at REAL
                )
            """)
            conn.commit()
    
    def protect_data(self, data: Dict[str, Any], protection_level: str = "standard", 
                    access_required: str = "user") -> ProtectedData:
        """Proteger datos con enmascaramiento."""
        data_id = hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()[:16]
        
        # Crear versión enmascarada
        masked_data = self._create_masked_data(data, protection_level)
        
        protected = ProtectedData(
            original_data=data,
            masked_data=masked_data,
            protection_level=protection_level,
            access_required=access_required,
            created_at=time.time()
        )
        
        # Guardar en cache y base de datos
        self._cache_protected_data(data_id, protected)
        self._persist_protected_data(data_id, protected)
        
        return protected
    
    def reveal_data(self, data_id: str, access_level: str = "user") -> Optional[Dict[str, Any]]:
        """Revelar datos protegidos si hay acceso suficiente."""
        # Buscar en cache primero
        if data_id in self.protection_cache:
            protected = self.protection_cache[data_id]
            if self._check_access(protected.access_required, access_level):
                return protected.original_data
        
        # Buscar en base de datos
        try:
            with sqlite3.connect(str(self.db_path)) as conn:
                cursor = conn.execute("""
                    SELECT original_data, access_required, expires_at
                    FROM protected_data 
                    WHERE id = ? 
                    AND (expires_at IS NULL OR expires_at > ?)
                """, (data_id, time.time()))
                
                row = cursor.fetchone()
                if row:
                    access_required = row[1]
                    if self._check_access(access_required, access_level):
                        return json.loads(row[0])
        except Exception:
            pass
        
        return None
    
    def _create_masked_data(self, data: Dict[str, Any], protection_level: str) -> Dict[str, Any]:
        """Crear versión enmascarada de datos."""
        masked = {}
        sensitive_fields = ["password", "token", "secret", "key", "hash"]
        
        for key, value in data.items():
            if any(field in key.lower() for field in sensitive_fields):
                if protection_level == "high":
                    masked[key] = "***REDACTED***"
                else:
                    masked[key] = f"{str(value)[:4]}***"
            else:
                masked[key] = value
        
        return masked
    
    def _check_access(self, required: str, provided: str) -> bool:
        """Verificar nivel de acceso."""
        access_levels = {"public": 0, "user": 1, "admin": 2, "system": 3}
        return access_levels.get(provided, 0) >= access_levels.get(required, 0)
    
    def _cache_protected_data(self, data_id: str, protected: ProtectedData) -> None:
        """Guardar en cache con LRU."""
        if len(self.protection_cache) >= self.max_cache_size:
            # Eliminar entrada más antigua
            oldest_key = min(self.protection_cache.keys(), 
                           key=lambda k: self.protection_cache[k].created_at)
            del self.protection_cache[oldest_key]
        
        self.protection_cache[data_id] = protected
    
    def _persist_protected_data(self, data_id: str, protected: ProtectedData) -> None:
        """Persistir datos protegidos en base de datos."""
        try:
            with sqlite3.connect(str(self.db_path)) as conn:
                conn.execute("""
                    INSERT OR REPLACE INTO protected_data 
                    (id, original_data, masked_data, protection_level, access_required, created_at, expires_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    data_id,
                    json.dumps(protected.original_data),
                    json.dumps(protected.masked_data),
                    protected.protection_level,
                    protected.access_required,
                    protected.created_at,
                    protected.expires_at
                ))
                conn.commit()
        except Exception:
            pass
    
    def get_masking_status(self) -> Dict[str, Any]:
        """Obtener estado del masking."""
        return {
            "masking_status": self.masking_status.value,
            "cached_items": len(self.protection_cache),
            "max_cache_size": self.max_cache_size,
            "database_path": str(self.db_path)
        }
    
    def cleanup_expired_cache(self) -> int:
        """Limpiar entradas de caché expiradas. Retorna número de entradas eliminadas."""
        current_time = time.time()
        expired_keys = []
        
        for data_id, protected in self.protection_cache.items():
            if protected.expires_at and protected.expires_at < current_time:
                expired_keys.append(data_id)
        
        for key in expired_keys:
            del self.protection_cache[key]
        
        # Forzar garbage collection si se eliminaron entradas
        if expired_keys:
            gc.collect()
        
        return len(expired_keys)
    
    def optimize_memory(self) -> Dict[str, Any]:
        """Optimizar uso de memoria del componente."""
        before_cleanup = len(self.protection_cache)
        expired_removed = self.cleanup_expired_cache()
        
        # Si el caché sigue grande, eliminar entradas más antiguas
        if len(self.protection_cache) > self.max_cache_size * 0.8:
            sorted_items = sorted(
                self.protection_cache.items(),
                key=lambda x: x[1].created_at
            )
            to_remove = int(len(sorted_items) * 0.2)  # Eliminar 20% más antiguo
            for i in range(to_remove):
                del self.protection_cache[sorted_items[i][0]]
            gc.collect()
        
        after_cleanup = len(self.protection_cache)
        
        return {
            "expired_removed": expired_removed,
            "cache_before": before_cleanup,
            "cache_after": after_cleanup,
            "memory_optimized": True
        }


# ── SOCIAL_NOTE ───────────────────────────────────────────────────────
class SocialNote(SocialComponent):
    """
    Implementación de SOCIAL_NOTE - registro pasivo y acumulación.
    LOW_RAM: rotación de logs, escritura batch.
    """
    
    def __init__(self):
        super().__init__("social_note", "note")
        self.note_status = NoteStatus.NOTE_READY
        self.batch_buffer: List[LogEntry] = []
        self.batch_size = 50  # Escribir en batches
        self.max_log_entries = 10000  # LOW_RAM limit
        
    def _ensure_database(self) -> None:
        """Asegurar tabla de logs."""
        super()._ensure_database()
        # Ya creada en base class
    
    def log_event(self, component: str, level: str, message: str, 
                  data: Optional[Dict[str, Any]] = None) -> bool:
        """Registrar evento."""
        try:
            entry = LogEntry(
                timestamp=time.time(),
                component=component,
                level=level,
                message=message,
                data=data or {}
            )
            
            # Agregar al buffer
            self.batch_buffer.append(entry)
            
            # Escribir batch si es necesario
            if len(self.batch_buffer) >= self.batch_size:
                self._flush_batch()
            
            return True
        except Exception:
            return False
    
    def _flush_batch(self) -> None:
        """Escribir batch de logs a base de datos."""
        if not self.batch_buffer:
            return
        
        try:
            with sqlite3.connect(str(self.db_path)) as conn:
                for entry in self.batch_buffer:
                    conn.execute("""
                        INSERT INTO social_logs 
                        (timestamp, component, level, message, data)
                        VALUES (?, ?, ?, ?, ?)
                    """, (
                        entry.timestamp,
                        entry.component,
                        entry.level,
                        entry.message,
                        json.dumps(entry.data)
                    ))
                conn.commit()
            
            self.batch_buffer.clear()
            self._cleanup_old_logs()
        except Exception:
            pass
    
    def _cleanup_old_logs(self) -> None:
        """Limpiar logs antiguos para mantener LOW_RAM."""
        try:
            with sqlite3.connect(str(self.db_path)) as conn:
                # Contar entradas totales
                cursor = conn.execute("SELECT COUNT(*) FROM social_logs")
                total = cursor.fetchone()[0]
                
                if total > self.max_log_entries:
                    # Eliminar las más antiguas
                    to_delete = total - self.max_log_entries
                    cursor = conn.execute("""
                        DELETE FROM social_logs 
                        ORDER BY timestamp ASC 
                        LIMIT ?
                    """, (to_delete,))
                    conn.commit()
        except Exception:
            pass
    
    def get_logs(self, component: Optional[str] = None, 
                 level: Optional[str] = None, 
                 limit: int = 100) -> List[LogEntry]:
        """Obtener logs filtrados."""
        try:
            query = "SELECT timestamp, component, level, message, data FROM social_logs WHERE 1=1"
            params = []
            
            if component:
                query += " AND component = ?"
                params.append(component)
            
            if level:
                query += " AND level = ?"
                params.append(level)
            
            query += " ORDER BY timestamp DESC LIMIT ?"
            params.append(limit)
            
            with sqlite3.connect(str(self.db_path)) as conn:
                cursor = conn.execute(query, params)
                entries = []
                for row in cursor.fetchall():
                    entries.append(LogEntry(
                        timestamp=row[0],
                        component=row[1],
                        level=row[2],
                        message=row[3],
                        data=json.loads(row[4]) if row[4] else {}
                    ))
                return entries
        except Exception:
            return []
    
    def get_note_status(self) -> Dict[str, Any]:
        """Obtener estado del note."""
        # Flush buffer antes de reportar
        self._flush_batch()
        
        try:
            with sqlite3.connect(str(self.db_path)) as conn:
                cursor = conn.execute("SELECT COUNT(*) FROM social_logs")
                total_logs = cursor.fetchone()[0]
        except Exception:
            total_logs = 0
        
        return {
            "note_status": self.note_status.value,
            "total_logs": total_logs,
            "buffer_size": len(self.batch_buffer),
            "batch_size": self.batch_size,
            "max_log_entries": self.max_log_entries
        }
    
    def flush_and_optimize(self) -> Dict[str, Any]:
        """Flush buffer y optimizar memoria."""
        buffer_before = len(self.batch_buffer)
        self._flush_batch()
        
        # Limpiar logs antiguos
        self._cleanup_old_logs()
        
        # Forzar garbage collection
        gc.collect()
        
        return {
            "buffer_flushed": buffer_before,
            "optimization_complete": True,
            "memory_freed": True
        }
    
    def get_memory_usage(self) -> Dict[str, Any]:
        """Obtener información de uso de memoria."""
        return {
            "buffer_entries": len(self.batch_buffer),
            "buffer_size_bytes": len(self.batch_buffer) * 100,  # Estimación
            "total_logs_approx": self.max_log_entries,
            "memory_optimized": len(self.batch_buffer) < self.batch_size
        }


# ── Registro Central de Componentes Sociales ───────────────────────────────
class SocialComponentsRegistry:
    """
    Registro central de componentes sociales - LOW_RAM singleton.
    """
    
    _instance = None
    _initialized = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not self._initialized:
            self._components = {
                "social_scheduler": SocialScheduler(),
                "social_masking": SocialMasking(),
                "social_note": SocialNote(),
                "social_drip": SocialDrip(),
                "social_chair": SocialChair()
            }
            self._initialized = True
    
    @classmethod
    def get(cls) -> 'SocialComponentsRegistry':
        """Obtener instancia singleton."""
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance
    
    @classmethod
    def reset(cls):
        """Reset singleton para testing (USE WITH CAUTION)."""
        cls._instance = None
        cls._initialized = False
    
    def get_component(self, component_id: str) -> Optional[SocialComponent]:
        """Obtener componente por ID."""
        return self._components.get(component_id)
    
    def activate_all(self) -> Dict[str, bool]:
        """Activar todos los componentes."""
        results = {}
        for component_id, component in self._components.items():
            results[component_id] = component.activate()
        gc.collect()
        return results
    
    def status_report(self) -> Dict[str, Any]:
        """Reporte completo de todos los componentes."""
        report = {
            "registry_status": "active",
            "total_components": len(self._components),
            "active_components": 0,
            "components": {}
        }
        
        for component_id, component in self._components.items():
            component_report = component.get_status_report()
            report["components"][component_id] = component_report
            
            if component_report["status"] == "active":
                report["active_components"] += 1
        
        return report
    
    def optimize_memory(self) -> Dict[str, Any]:
        """Optimizar memoria de todos los componentes."""
        results = {
            "components_optimized": 0,
            "total_components": len(self._components),
            "details": {}
        }
        
        # Optimizar SocialMasking
        masking = self._components.get("social_masking")
        if masking:
            masking_result = masking.optimize_memory()
            results["details"]["social_masking"] = masking_result
            results["components_optimized"] += 1
        
        # Optimizar SocialNote
        note = self._components.get("social_note")
        if note:
            note_result = note.flush_and_optimize()
            results["details"]["social_note"] = note_result
            results["components_optimized"] += 1
        
        # Forzar garbage collection global
        gc.collect()
        
        results["memory_optimized"] = True
        return results
    
    def get_memory_report(self) -> Dict[str, Any]:
        """Obtener reporte de uso de memoria de todos los componentes."""
        import psutil
        process = psutil.Process()
        
        memory_info = {
            "process_memory_mb": process.memory_info().rss / 1024 / 1024,
            "components": {}
        }
        
        # Reporte de SocialNote
        note = self._components.get("social_note")
        if note:
            memory_info["components"]["social_note"] = note.get_memory_usage()
        
        # Reporte de SocialMasking
        masking = self._components.get("social_masking")
        if masking:
            masking_status = masking.get_masking_status()
            memory_info["components"]["social_masking"] = {
                "cached_items": masking_status["cached_items"],
                "max_cache_size": masking_status["max_cache_size"],
                "cache_usage_percent": (masking_status["cached_items"] / masking_status["max_cache_size"]) * 100
            }
        
        return memory_info


class SocialDripStatus(Enum):
    """Estados del componente SOCIAL_DRIP."""
    DRIP_READY = "DRIP_READY"
    DRIP_LIMITED = "DRIP_LIMITED"
    DRIP_BLOCKED = "DRIP_BLOCKED"
    DRIP_ERROR = "DRIP_ERROR"


@dataclass
class DripRequest:
    """Solicitud de rate limiting."""
    client_id: str
    endpoint: str
    timestamp: float
    weight: int = 1  # Peso de la solicitud (1-10)
    
    def __post_init__(self):
        if self.timestamp == 0:
            self.timestamp = time.time()


@dataclass
class DripLimits:
    """Límites de rate limiting."""
    requests_per_second: int = 10
    requests_per_minute: int = 100
    requests_per_hour: int = 1000
    max_weight_per_second: int = 50
    max_weight_per_minute: int = 500
    
    def __post_init__(self):
        # Validar límites LOW_RAM
        self.requests_per_second = min(self.requests_per_second, 100)
        self.requests_per_minute = min(self.requests_per_minute, 1000)
        self.requests_per_hour = min(self.requests_per_hour, 10000)


class SocialDrip(SocialComponent):
    """
    SOCIAL_DRIP - Rate Limiting Component
    Control de flujo de solicitudes con algoritmos LOW_RAM.
    """
    
    def __init__(self):
        super().__init__("social_drip", "drip")
        self.drip_status = SocialDripStatus.DRIP_READY
        self.default_limits = DripLimits()
        self.client_limits: Dict[str, DripLimits] = {}
        self.request_history: Dict[str, List[DripRequest]] = {}
        self.blocked_clients: Dict[str, float] = {}  # client_id -> unblock_time
        self.max_history_size = 1000  # Límite LOW_RAM
        self.cleanup_interval = 300  # 5 minutos
        self.last_cleanup = time.time()
    
    def activate(self) -> bool:
        """Activar componente SOCIAL_DRIP."""
        try:
            # Inicializar historia de solicitudes
            self.request_history.clear()
            self.blocked_clients.clear()
            self.client_limits.clear()
            self.last_cleanup = time.time()
            
            self.drip_status = SocialDripStatus.DRIP_READY
            self.status = SocialComponentStatus.ACTIVE
            self.last_activity = time.time()
            return True
        except Exception as e:
            self.drip_status = SocialDripStatus.DRIP_ERROR
            return False
    
    def deactivate(self) -> bool:
        """Desactivar componente SOCIAL_DRIP."""
        try:
            # Limpiar datos
            self.request_history.clear()
            self.blocked_clients.clear()
            
            self.drip_status = SocialDripStatus.DRIP_READY
            self.status = SocialComponentStatus.INACTIVE
            return True
        except Exception:
            return False
    
    def check_request(self, client_id: str, endpoint: str, weight: int = 1) -> Dict[str, Any]:
        """
        Verificar si una solicitud está permitida según rate limiting.
        
        Args:
            client_id: Identificador del cliente
            endpoint: Endpoint solicitado
            weight: Peso de la solicitud (1-10)
            
        Returns:
            Dict con resultado de verificación
        """
        try:
            current_time = time.time()
            
            # Verificar si cliente está bloqueado
            if client_id in self.blocked_clients:
                if current_time < self.blocked_clients[client_id]:
                    return {
                        "allowed": False,
                        "reason": "client_blocked",
                        "unblock_time": self.blocked_clients[client_id],
                        "retry_after": int(self.blocked_clients[client_id] - current_time)
                    }
                else:
                    # Desbloquear cliente
                    del self.blocked_clients[client_id]
            
            # Limpiar historia antigua (LOW_RAM optimization)
            self._cleanup_old_requests(current_time)
            
            # Obtener límites para el cliente
            limits = self.client_limits.get(client_id, self.default_limits)
            
            # Crear solicitud
            request = DripRequest(
                client_id=client_id,
                endpoint=endpoint,
                timestamp=current_time,
                weight=min(max(weight, 1), 10)  # Limitar peso 1-10
            )
            
            # Verificar límites
            violation = self._check_limits_violation(client_id, request, limits, current_time)
            
            if violation:
                # Aplicar penalización según gravedad
                if violation["severity"] == "critical":
                    # Bloquear temporalmente
                    block_duration = min(300, violation["excess"] * 10)  # Máx 5 min
                    self.blocked_clients[client_id] = current_time + block_duration
                    
                    return {
                        "allowed": False,
                        "reason": "rate_limit_exceeded_critical",
                        "block_duration": block_duration,
                        "retry_after": block_duration,
                        "limits": {
                            "requests_per_second": limits.requests_per_second,
                            "requests_per_minute": limits.requests_per_minute,
                            "requests_per_hour": limits.requests_per_hour
                        }
                    }
                else:
                    return {
                        "allowed": False,
                        "reason": "rate_limit_exceeded",
                        "retry_after": violation["retry_after"],
                        "current_usage": violation["current_usage"],
                        "limits": {
                            "requests_per_second": limits.requests_per_second,
                            "requests_per_minute": limits.requests_per_minute,
                            "requests_per_hour": limits.requests_per_hour
                        }
                    }
            
            # Registrar solicitud permitida
            self._record_request(request)
            
            return {
                "allowed": True,
                "request_id": f"drip_{int(current_time)}_{hash(client_id) % 10000}",
                "remaining_requests": self._calculate_remaining_requests(client_id, limits, current_time),
                "reset_time": self._calculate_reset_time(client_id, limits, current_time)
            }
            
        except Exception as e:
            self.drip_status = SocialDripStatus.DRIP_ERROR
            return {
                "allowed": False,
                "reason": "internal_error",
                "error": str(e)[:100]
            }
    
    def _check_limits_violation(self, client_id: str, request: DripRequest, limits: DripLimits, current_time: float) -> Optional[Dict[str, Any]]:
        """Verificar violación de límites de rate limiting."""
        history = self.request_history.get(client_id, [])
        
        if not history:
            return None
        
        # Verificar límite por segundo
        second_requests = [r for r in history if current_time - r.timestamp < 1.0]
        second_weight = sum(r.weight for r in second_requests)
        
        if len(second_requests) >= limits.requests_per_second or second_weight + request.weight > limits.max_weight_per_second:
            return {
                "severity": "high",
                "excess": len(second_requests) - limits.requests_per_second + 1,
                "retry_after": 1,
                "current_usage": {
                    "requests_per_second": len(second_requests),
                    "weight_per_second": second_weight
                }
            }
        
        # Verificar límite por minuto
        minute_requests = [r for r in history if current_time - r.timestamp < 60.0]
        minute_weight = sum(r.weight for r in minute_requests)
        
        if len(minute_requests) >= limits.requests_per_minute or minute_weight + request.weight > limits.max_weight_per_minute:
            excess = len(minute_requests) - limits.requests_per_minute + 1
            severity = "critical" if excess > 10 else "high"
            
            return {
                "severity": severity,
                "excess": excess,
                "retry_after": 60 - int(current_time - minute_requests[0].timestamp),
                "current_usage": {
                    "requests_per_minute": len(minute_requests),
                    "weight_per_minute": minute_weight
                }
            }
        
        # Verificar límite por hora
        hour_requests = [r for r in history if current_time - r.timestamp < 3600.0]
        
        if len(hour_requests) >= limits.requests_per_hour:
            return {
                "severity": "medium",
                "excess": len(hour_requests) - limits.requests_per_hour + 1,
                "retry_after": 3600 - int(current_time - hour_requests[0].timestamp),
                "current_usage": {
                    "requests_per_hour": len(hour_requests)
                }
            }
        
        return None
    
    def _record_request(self, request: DripRequest) -> None:
        """Registrar solicitud en historia."""
        if request.client_id not in self.request_history:
            self.request_history[request.client_id] = []
        
        # Agregar solicitud
        self.request_history[request.client_id].append(request)
        
        # Limitar tamaño de historia (LOW_RAM)
        if len(self.request_history[request.client_id]) > self.max_history_size:
            # Mantener solo solicitudes recientes (última hora)
            cutoff_time = time.time() - 3600
            self.request_history[request.client_id] = [
                r for r in self.request_history[request.client_id] 
                if r.timestamp > cutoff_time
            ]
    
    def _cleanup_old_requests(self, current_time: float) -> None:
        """Limpiar solicitudes antiguas (LOW_RAM optimization)."""
        # Ejecutar cleanup cada 5 minutos
        if current_time - self.last_cleanup < self.cleanup_interval:
            return
        
        cutoff_time = current_time - 3600  # Mantener solo última hora
        
        for client_id in list(self.request_history.keys()):
            # Filtrar solicitudes antiguas
            old_count = len(self.request_history[client_id])
            self.request_history[client_id] = [
                r for r in self.request_history[client_id] 
                if r.timestamp > cutoff_time
            ]
            
            # Eliminar clientes sin solicitudes
            if not self.request_history[client_id]:
                del self.request_history[client_id]
        
        # Limpiar clientes bloqueados expirados
        expired_blocked = [
            client_id for client_id, unblock_time in self.blocked_clients.items()
            if current_time >= unblock_time
        ]
        for client_id in expired_blocked:
            del self.blocked_clients[client_id]
        
        self.last_cleanup = current_time
    
    def _calculate_remaining_requests(self, client_id: str, limits: DripLimits, current_time: float) -> Dict[str, int]:
        """Calcular solicitudes restantes."""
        history = self.request_history.get(client_id, [])
        
        # Solicitudes en último minuto
        minute_requests = [r for r in history if current_time - r.timestamp < 60.0]
        remaining_minute = max(0, limits.requests_per_minute - len(minute_requests))
        
        # Solicitudes en última hora
        hour_requests = [r for r in history if current_time - r.timestamp < 3600.0]
        remaining_hour = max(0, limits.requests_per_hour - len(hour_requests))
        
        return {
            "per_minute": remaining_minute,
            "per_hour": remaining_hour
        }
    
    def _calculate_reset_time(self, client_id: str, limits: DripLimits, current_time: float) -> int:
        """Calcular tiempo de reset de límites."""
        history = self.request_history.get(client_id, [])
        
        if not history:
            return 60
        
        # Encontrar la solicitud más antigua en el último minuto
        minute_requests = [r for r in history if current_time - r.timestamp < 60.0]
        
        if minute_requests:
            oldest_request = min(minute_requests, key=lambda r: r.timestamp)
            return int(60 - (current_time - oldest_request.timestamp))
        
        return 60
    
    def set_client_limits(self, client_id: str, limits: DripLimits) -> bool:
        """Establecer límites personalizados para un cliente."""
        try:
            self.client_limits[client_id] = limits
            return True
        except Exception:
            return False
    
    def get_client_status(self, client_id: str) -> Dict[str, Any]:
        """Obtener estado de rate limiting de un cliente."""
        current_time = time.time()
        history = self.request_history.get(client_id, [])
        limits = self.client_limits.get(client_id, self.default_limits)
        
        # Calcular uso actual
        second_requests = [r for r in history if current_time - r.timestamp < 1.0]
        minute_requests = [r for r in history if current_time - r.timestamp < 60.0]
        hour_requests = [r for r in history if current_time - r.timestamp < 3600.0]
        
        # Verificar si está bloqueado
        is_blocked = client_id in self.blocked_clients and current_time < self.blocked_clients[client_id]
        
        return {
            "client_id": client_id,
            "is_blocked": is_blocked,
            "unblock_time": self.blocked_clients.get(client_id, 0) if is_blocked else None,
            "current_usage": {
                "requests_per_second": len(second_requests),
                "requests_per_minute": len(minute_requests),
                "requests_per_hour": len(hour_requests),
                "weight_per_second": sum(r.weight for r in second_requests),
                "weight_per_minute": sum(r.weight for r in minute_requests)
            },
            "limits": {
                "requests_per_second": limits.requests_per_second,
                "requests_per_minute": limits.requests_per_minute,
                "requests_per_hour": limits.requests_per_hour,
                "max_weight_per_second": limits.max_weight_per_second,
                "max_weight_per_minute": limits.max_weight_per_minute
            },
            "remaining": self._calculate_remaining_requests(client_id, limits, current_time)
        }
    
    def get_drip_status(self) -> Dict[str, Any]:
        """Obtener estado completo del componente SOCIAL_DRIP."""
        current_time = time.time()
        
        # Estadísticas generales
        total_clients = len(self.request_history)
        blocked_clients = len([
            client_id for client_id, unblock_time in self.blocked_clients.items()
            if current_time < unblock_time
        ])
        
        # Calcular solicitudes totales recientes
        total_requests_minute = sum(
            len([r for r in history if current_time - r.timestamp < 60.0])
            for history in self.request_history.values()
        )
        
        total_requests_hour = sum(
            len([r for r in history if current_time - r.timestamp < 3600.0])
            for history in self.request_history.values()
        )
        
        return {
            "drip_status": self.drip_status.value,
            "component_status": self.status.value,
            "total_clients": total_clients,
            "blocked_clients": blocked_clients,
            "recent_requests": {
                "per_minute": total_requests_minute,
                "per_hour": total_requests_hour
            },
            "default_limits": {
                "requests_per_second": self.default_limits.requests_per_second,
                "requests_per_minute": self.default_limits.requests_per_minute,
                "requests_per_hour": self.default_limits.requests_per_hour
            },
            "memory_usage": {
                "history_entries": sum(len(history) for history in self.request_history.values()),
                "max_history_size": self.max_history_size,
                "cleanup_interval": self.cleanup_interval
            },
            "last_cleanup": self.last_cleanup,
            "created_at": self.created_at,
            "last_activity": self.last_activity
        }
    
    def get_status_report(self) -> Dict[str, Any]:
        """Reporte de estado para el registry."""
        drip_status = self.get_drip_status()
        
        return {
            "component_id": self.component_id,
            "component_type": self.component_type,
            "status": self.status.value,
            "created_at": self.created_at,
            "last_activity": self.last_activity,
            "metadata": self.metadata.copy(),
            "drip_status": drip_status["drip_status"],
            "total_clients": drip_status["total_clients"],
            "blocked_clients": drip_status["blocked_clients"],
            "recent_requests_per_minute": drip_status["recent_requests"]["per_minute"]
        }


class SocialChairStatus(Enum):
    """Estados del componente SOCIAL_CHAIR."""
    CHAIR_READY = "CHAIR_READY"
    CHAIR_COORDINATING = "CHAIR_COORDINATING"
    CHAIR_PAUSED = "CHAIR_PAUSED"
    CHAIR_ERROR = "CHAIR_ERROR"


@dataclass
class CoordinationTask:
    """Tarea de coordinación."""
    task_id: str
    coordinator_id: str
    participants: List[str]
    task_type: str
    priority: int
    data: Dict[str, Any]
    created_at: float
    timeout: float = 300.0  # 5 minutos default
    
    def __post_init__(self):
        if self.created_at == 0:
            self.created_at = time.time()


@dataclass
class CoordinationSession:
    """Sesión de coordinación activa."""
    session_id: str
    task: CoordinationTask
    status: str = "pending"
    start_time: float = 0.0
    end_time: float = 0.0
    results: Dict[str, Any] = None
    participants_status: Dict[str, str] = None
    
    def __post_init__(self):
        if self.start_time == 0:
            self.start_time = time.time()
        if self.results is None:
            self.results = {}
        if self.participants_status is None:
            self.participants_status = {}


class SocialChair(SocialComponent):
    """
    SOCIAL_CHAIR - Coordination Component
    Coordinación de tareas entre múltiples participantes con LOW_RAM optimization.
    """
    
    def __init__(self):
        super().__init__("social_chair", "chair")
        self.chair_status = SocialChairStatus.CHAIR_READY
        self.active_sessions: Dict[str, CoordinationSession] = {}
        self.pending_tasks: List[CoordinationTask] = []
        self.completed_tasks: List[CoordinationTask] = []
        self.coordinators: Dict[str, str] = {}  # coordinator_id -> status
        self.max_active_sessions = 10  # Límite LOW_RAM
        self.max_pending_tasks = 50
        self.session_timeout = 300  # 5 minutos
        self.cleanup_interval = 600  # 10 minutos
        self.last_cleanup = time.time()
    
    def activate(self) -> bool:
        """Activar componente SOCIAL_CHAIR."""
        try:
            # Inicializar estructuras de coordinación
            self.active_sessions.clear()
            self.pending_tasks.clear()
            self.completed_tasks.clear()
            self.coordinators.clear()
            self.last_cleanup = time.time()
            
            self.chair_status = SocialChairStatus.CHAIR_READY
            self.status = SocialComponentStatus.ACTIVE
            self.last_activity = time.time()
            return True
        except Exception as e:
            self.chair_status = SocialChairStatus.CHAIR_ERROR
            return False
    
    def deactivate(self) -> bool:
        """Desactivar componente SOCIAL_CHAIR."""
        try:
            # Cancelar sesiones activas
            for session_id in list(self.active_sessions.keys()):
                self.cancel_session(session_id)
            
            # Limpiar estructuras
            self.active_sessions.clear()
            self.pending_tasks.clear()
            self.coordinators.clear()
            
            self.chair_status = SocialChairStatus.CHAIR_READY
            self.status = SocialComponentStatus.INACTIVE
            return True
        except Exception:
            return False
    
    def create_coordination_task(self, coordinator_id: str, participants: List[str], 
                                task_type: str, priority: int = 1, 
                                data: Dict[str, Any] = None, timeout: float = 300.0) -> Dict[str, Any]:
        """
        Crear tarea de coordinación.
        
        Args:
            coordinator_id: ID del coordinador
            participants: Lista de participantes
            task_type: Tipo de tarea
            priority: Prioridad (1-10)
            data: Datos adicionales
            timeout: Timeout en segundos
            
        Returns:
            Dict con resultado de creación
        """
        try:
            current_time = time.time()
            
            # Validar límites LOW_RAM
            if len(self.pending_tasks) >= self.max_pending_tasks:
                return {
                    "success": False,
                    "error": "max_pending_tasks_exceeded",
                    "limit": self.max_pending_tasks
                }
            
            # Validar participantes
            if not participants or len(participants) > 20:  # Límite LOW_RAM
                return {
                    "success": False,
                    "error": "invalid_participants",
                    "min_required": 1,
                    "max_allowed": 20
                }
            
            # Crear tarea
            task = CoordinationTask(
                task_id=f"chair_{int(current_time)}_{hash(coordinator_id) % 10000}",
                coordinator_id=coordinator_id,
                participants=participants.copy(),
                task_type=task_type,
                priority=min(max(priority, 1), 10),
                data=data.copy() if data else {},
                created_at=current_time,
                timeout=min(timeout, 1800)  # Máx 30 min
            )
            
            # Agregar a pendientes
            self.pending_tasks.append(task)
            
            # Ordenar por prioridad
            self.pending_tasks.sort(key=lambda t: t.priority, reverse=True)
            
            # Registrar coordinador
            self.coordinators[coordinator_id] = "active"
            
            return {
                "success": True,
                "task_id": task.task_id,
                "status": "pending",
                "priority": task.priority,
                "participants_count": len(participants),
                "estimated_duration": task.timeout
            }
            
        except Exception as e:
            self.chair_status = SocialChairStatus.CHAIR_ERROR
            return {
                "success": False,
                "error": "internal_error",
                "details": str(e)[:100]
            }
    
    def start_coordination(self, task_id: str) -> Dict[str, Any]:
        """
        Iniciar sesión de coordinación para una tarea.
        
        Args:
            task_id: ID de la tarea a coordinar
            
        Returns:
            Dict con resultado de inicio
        """
        try:
            # Buscar tarea pendiente
            task = None
            for i, t in enumerate(self.pending_tasks):
                if t.task_id == task_id:
                    task = t
                    del self.pending_tasks[i]
                    break
            
            if not task:
                return {
                    "success": False,
                    "error": "task_not_found",
                    "task_id": task_id
                }
            
            # Validar límite de sesiones activas
            if len(self.active_sessions) >= self.max_active_sessions:
                # Re-agregar a pendientes
                self.pending_tasks.append(task)
                return {
                    "success": False,
                    "error": "max_active_sessions_exceeded",
                    "limit": self.max_active_sessions
                }
            
            # Crear sesión de coordinación
            session = CoordinationSession(
                session_id=f"session_{int(time.time())}_{hash(task_id) % 10000}",
                task=task,
                status="active"
            )
            
            # Inicializar estado de participantes
            for participant in task.participants:
                session.participants_status[participant] = "pending"
            
            # Agregar a sesiones activas
            self.active_sessions[session.session_id] = session
            
            # Actualizar estado
            self.chair_status = SocialChairStatus.CHAIR_COORDINATING
            self.last_activity = time.time()
            
            return {
                "success": True,
                "session_id": session.session_id,
                "task_id": task.task_id,
                "status": "active",
                "participants": task.participants,
                "timeout": task.timeout
            }
            
        except Exception as e:
            self.chair_status = SocialChairStatus.CHAIR_ERROR
            return {
                "success": False,
                "error": "internal_error",
                "details": str(e)[:100]
            }
    
    def update_participant_status(self, session_id: str, participant_id: str, 
                                 status: str, result: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Actualizar estado de un participante en sesión de coordinación.
        
        Args:
            session_id: ID de la sesión
            participant_id: ID del participante
            status: Nuevo estado ("pending", "active", "completed", "failed")
            result: Resultado del participante
            
        Returns:
            Dict con resultado de actualización
        """
        try:
            # Validar sesión activa
            if session_id not in self.active_sessions:
                return {
                    "success": False,
                    "error": "session_not_found",
                    "session_id": session_id
                }
            
            session = self.active_sessions[session_id]
            
            # Validar participante
            if participant_id not in session.participants_status:
                return {
                    "success": False,
                    "error": "participant_not_found",
                    "participant_id": participant_id
                }
            
            # Actualizar estado
            session.participants_status[participant_id] = status
            
            # Guardar resultado si se proporciona
            if result:
                session.results[participant_id] = result
            
            # Verificar si todos los participantes completaron
            completed_count = sum(
                1 for p_status in session.participants_status.values()
                if p_status in ["completed", "failed"]
            )
            
            # Si todos completaron, cerrar sesión
            if completed_count == len(session.participants_status):
                session.status = "completed"
                session.end_time = time.time()
                
                # Mover a completados
                self.completed_tasks.append(session.task)
                del self.active_sessions[session_id]
                
                # Actualizar estado del chair
                if not self.active_sessions:
                    self.chair_status = SocialChairStatus.CHAIR_READY
                
                return {
                    "success": True,
                    "session_completed": True,
                    "session_id": session_id,
                    "final_status": session.status,
                    "duration": session.end_time - session.start_time,
                    "participants_completed": completed_count
                }
            
            self.last_activity = time.time()
            
            return {
                "success": True,
                "session_id": session_id,
                "participant_id": participant_id,
                "new_status": status,
                "participants_completed": completed_count,
                "participants_total": len(session.participants_status)
            }
            
        except Exception as e:
            self.chair_status = SocialChairStatus.CHAIR_ERROR
            return {
                "success": False,
                "error": "internal_error",
                "details": str(e)[:100]
            }
    
    def cancel_session(self, session_id: str) -> Dict[str, Any]:
        """
        Cancelar sesión de coordinación activa.
        
        Args:
            session_id: ID de la sesión a cancelar
            
        Returns:
            Dict con resultado de cancelación
        """
        try:
            if session_id not in self.active_sessions:
                return {
                    "success": False,
                    "error": "session_not_found",
                    "session_id": session_id
                }
            
            session = self.active_sessions[session_id]
            session.status = "cancelled"
            session.end_time = time.time()
            
            # Mover tarea a completados (como cancelada)
            self.completed_tasks.append(session.task)
            
            # Eliminar sesión activa
            del self.active_sessions[session_id]
            
            # Actualizar estado del chair
            if not self.active_sessions:
                self.chair_status = SocialChairStatus.CHAIR_READY
            
            return {
                "success": True,
                "session_id": session_id,
                "status": "cancelled",
                "duration": session.end_time - session.start_time
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": "internal_error",
                "details": str(e)[:100]
            }
    
    def get_session_status(self, session_id: str) -> Dict[str, Any]:
        """Obtener estado detallado de una sesión."""
        if session_id not in self.active_sessions:
            return {
                "found": False,
                "error": "session_not_found"
            }
        
        session = self.active_sessions[session_id]
        current_time = time.time()
        
        # Calcular tiempo restante
        time_elapsed = current_time - session.start_time
        time_remaining = max(0, session.task.timeout - time_elapsed)
        
        # Contar estados de participantes
        status_counts = {}
        for p_status in session.participants_status.values():
            status_counts[p_status] = status_counts.get(p_status, 0) + 1
        
        return {
            "found": True,
            "session_id": session_id,
            "task_id": session.task.task_id,
            "status": session.status,
            "coordinator_id": session.task.coordinator_id,
            "task_type": session.task.task_type,
            "priority": session.task.priority,
            "participants": session.task.participants,
            "participants_status": session.participants_status,
            "status_counts": status_counts,
            "time_elapsed": time_elapsed,
            "time_remaining": time_remaining,
            "timeout": session.task.timeout,
            "results": session.results.copy()
        }
    
    def get_chair_status(self) -> Dict[str, Any]:
        """Obtener estado completo del componente SOCIAL_CHAIR."""
        current_time = time.time()
        
        # Limpiar sesiones expiradas (LOW_RAM optimization)
        self._cleanup_expired_sessions(current_time)
        
        # Estadísticas generales
        total_participants = sum(
            len(session.participants_status) 
            for session in self.active_sessions.values()
        )
        
        completed_participants = sum(
            sum(1 for status in session.participants_status.values() 
                if status in ["completed", "failed"])
            for session in self.active_sessions.values()
        )
        
        return {
            "chair_status": self.chair_status.value,
            "component_status": self.status.value,
            "active_sessions": len(self.active_sessions),
            "pending_tasks": len(self.pending_tasks),
            "completed_tasks": len(self.completed_tasks),
            "total_coordinators": len(self.coordinators),
            "participants": {
                "total": total_participants,
                "completed": completed_participants,
                "pending": total_participants - completed_participants
            },
            "limits": {
                "max_active_sessions": self.max_active_sessions,
                "max_pending_tasks": self.max_pending_tasks,
                "session_timeout": self.session_timeout
            },
            "memory_usage": {
                "active_sessions": len(self.active_sessions),
                "pending_tasks": len(self.pending_tasks),
                "completed_tasks_kept": len(self.completed_tasks)
            },
            "last_cleanup": self.last_cleanup,
            "created_at": self.created_at,
            "last_activity": self.last_activity
        }
    
    def _cleanup_expired_sessions(self, current_time: float) -> None:
        """Limpiar sesiones expiradas (LOW_RAM optimization)."""
        # Ejecutar cleanup cada 10 minutos
        if current_time - self.last_cleanup < self.cleanup_interval:
            return
        
        expired_sessions = []
        
        for session_id, session in self.active_sessions.items():
            if current_time - session.start_time > session.task.timeout:
                expired_sessions.append(session_id)
        
        # Cancelar sesiones expiradas
        for session_id in expired_sessions:
            self.cancel_session(session_id)
        
        # Limitar tareas completadas (LOW_RAM)
        if len(self.completed_tasks) > 100:
            # Mantener solo las 100 más recientes
            self.completed_tasks = self.completed_tasks[-100:]
        
        self.last_cleanup = current_time
    
    def get_status_report(self) -> Dict[str, Any]:
        """Reporte de estado para el registry."""
        chair_status = self.get_chair_status()
        
        return {
            "component_id": self.component_id,
            "component_type": self.component_type,
            "status": self.status.value,
            "created_at": self.created_at,
            "last_activity": self.last_activity,
            "metadata": self.metadata.copy(),
            "chair_status": chair_status["chair_status"],
            "active_sessions": chair_status["active_sessions"],
            "pending_tasks": chair_status["pending_tasks"],
            "total_participants": chair_status["participants"]["total"]
        }


# ── Funciones de Utilidad LOW_RAM ─────────────────────────────────────
def cleanup_social_memory() -> None:
    """Forzar garbage collection para componentes sociales."""
    gc.collect()


def get_social_memory_usage() -> Dict[str, int]:
    """Retornar estadísticas de uso de memoria social."""
    return {
        "total_objects": len(gc.get_objects()),
        "collectable_objects": len([obj for obj in gc.get_objects() if gc.is_tracked(obj)]),
        "gc_stats": gc.get_stats() if hasattr(gc, 'get_stats') else {}
    }


# ── Validación de Módulo ─────────────────────────────────────────────
if __name__ == "__main__":
    import time
    # Test básico de importación y creación
    print("social_components.py - LOW_RAM compatible")
    print(f"Memory usage: {get_social_memory_usage()}")
    
    # Test registry
    registry = SocialComponentsRegistry.get()
    print(f"Registry creado con {registry.status_report()['total_components']} componentes")
    
    # Test activación
    activation_results = registry.activate_all()
    print(f"Activación: {activation_results}")
    
    # Test scheduler
    scheduler = registry.get_component("social_scheduler")
    if scheduler and isinstance(scheduler, SocialScheduler):
        print(f"Scheduler status: {scheduler.get_scheduler_status()}")
    
    print("✅ social_components.py importado y funcional")
