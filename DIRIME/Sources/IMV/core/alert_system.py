"""
Session 4 - Alert System
Sistema de alertas y notificaciones para SUITE SOBERANA
"""

import time
import json
import sqlite3
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Callable
from pathlib import Path
from dataclasses import dataclass, asdict
from enum import Enum
import threading


class AlertSeverity(Enum):
    """Niveles de severidad de alertas."""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class AlertCategory(Enum):
    """Categorías de alertas."""
    SYSTEM = "system"
    SECURITY = "security"
    PERFORMANCE = "performance"
    AVAILABILITY = "availability"
    BACKUP = "backup"


@dataclass
class Alert:
    """Representación de una alerta."""
    id: str
    timestamp: float
    severity: AlertSeverity
    category: AlertCategory
    title: str
    message: str
    component: str
    acknowledged: bool = False
    resolved: bool = False
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'timestamp': self.timestamp,
            'severity': self.severity.value,
            'category': self.category.value,
            'title': self.title,
            'message': self.message,
            'component': self.component,
            'acknowledged': self.acknowledged,
            'resolved': self.resolved,
            'metadata': self.metadata
        }


class AlertManager:
    """
    Gestor de alertas y notificaciones para Session 4.
    Monitorea condiciones críticas y genera alertas.
    """
    
    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = db_path or Path("RUNTIME/alerts.db")
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Configuración
        self.max_alerts = 1000
        self.alert_cooldown_seconds = 300  # 5 minutos entre alertas similares
        
        # Estado
        self.monitoring_active = False
        self.monitor_thread = None
        self.alert_handlers: List[Callable[[Alert], None]] = []
        self.recent_alerts: Dict[str, float] = {}  # Para cooldown
        
        # Umbrales de alerta
        self.thresholds = {
            'foundation_score_min': 80,
            'memory_usage_max_mb': 500,
            'api_error_rate_max': 5.0,  # porcentaje
            'response_time_max_ms': 1000,
            'inactive_components_max': 2
        }
        
        self._init_database()
    
    def _init_database(self):
        """Inicializar base de datos de alertas."""
        with sqlite3.connect(str(self.db_path)) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS alerts (
                    id TEXT PRIMARY KEY,
                    timestamp REAL NOT NULL,
                    severity TEXT NOT NULL,
                    category TEXT NOT NULL,
                    title TEXT NOT NULL,
                    message TEXT NOT NULL,
                    component TEXT NOT NULL,
                    acknowledged INTEGER DEFAULT 0,
                    resolved INTEGER DEFAULT 0,
                    metadata TEXT
                )
            """)
            
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_alerts_timestamp 
                ON alerts(timestamp DESC)
            """)
            
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_alerts_severity 
                ON alerts(severity)
            """)
            
            conn.commit()
    
    def start_monitoring(self):
        """Iniciar monitoreo de alertas."""
        if self.monitoring_active:
            return
        
        self.monitoring_active = True
        self.monitor_thread = threading.Thread(target=self._alert_monitoring_loop, daemon=True)
        self.monitor_thread.start()
        
        self.create_alert(
            AlertSeverity.INFO,
            AlertCategory.SYSTEM,
            "Alert Monitoring Started",
            "Alert monitoring system is now active",
            "alert_manager"
        )
    
    def stop_monitoring(self):
        """Detener monitoreo de alertas."""
        self.monitoring_active = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=5)
    
    def _alert_monitoring_loop(self):
        """Loop de monitoreo de alertas."""
        while self.monitoring_active:
            try:
                self._check_system_conditions()
            except Exception as e:
                print(f"Alert monitoring error: {e}")
            
            time.sleep(60)  # Verificar cada minuto
    
    def _check_system_conditions(self):
        """Verificar condiciones del sistema para generar alertas."""
        try:
            # Importar monitor
            from IMV.core.realtime_monitor import get_monitor
            monitor = get_monitor()
            
            # Obtener métricas
            metrics = monitor.get_current_metrics()
            health = monitor.get_system_health()
            
            if not metrics:
                return
            
            # Verificar foundation score
            foundation_score = metrics.get('foundation_score', 0)
            if foundation_score < self.thresholds['foundation_score_min']:
                self.create_alert(
                    AlertSeverity.WARNING,
                    AlertCategory.PERFORMANCE,
                    "Low Foundation Score",
                    f"Foundation score is {foundation_score}, below threshold {self.thresholds['foundation_score_min']}",
                    "foundation",
                    {'current_score': foundation_score, 'threshold': self.thresholds['foundation_score_min']}
                )
            
            # Verificar uso de memoria
            memory_mb = metrics.get('memory_usage_mb', 0)
            if memory_mb > self.thresholds['memory_usage_max_mb']:
                self.create_alert(
                    AlertSeverity.WARNING,
                    AlertCategory.PERFORMANCE,
                    "High Memory Usage",
                    f"Memory usage is {memory_mb:.1f} MB, above threshold {self.thresholds['memory_usage_max_mb']} MB",
                    "memory",
                    {'current_mb': memory_mb, 'threshold_mb': self.thresholds['memory_usage_max_mb']}
                )
            
            # Verificar componentes sociales
            social_active = metrics.get('social_components_active', 5)
            if social_active < 5:
                self.create_alert(
                    AlertSeverity.ERROR,
                    AlertCategory.AVAILABILITY,
                    "Social Components Down",
                    f"Only {social_active}/5 social components are active",
                    "social_components",
                    {'active_count': social_active, 'expected': 5}
                )
            
            # Verificar crypto seats
            crypto_active = metrics.get('crypto_seats_active', 8)
            if crypto_active < 8:
                self.create_alert(
                    AlertSeverity.ERROR,
                    AlertCategory.AVAILABILITY,
                    "Crypto Seats Down",
                    f"Only {crypto_active}/8 crypto seats are active",
                    "crypto_seats",
                    {'active_count': crypto_active, 'expected': 8}
                )
            
            # Verificar estado general
            if health.get('status') == 'critical':
                self.create_alert(
                    AlertSeverity.CRITICAL,
                    AlertCategory.SYSTEM,
                    "System Critical",
                    f"System health is critical: {health.get('health_percentage', 0)}%",
                    "system",
                    {'health_percentage': health.get('health_percentage', 0)}
                )
            
        except Exception as e:
            print(f"Error checking system conditions: {e}")
    
    def create_alert(self, severity: AlertSeverity, category: AlertCategory,
                    title: str, message: str, component: str,
                    metadata: Dict[str, Any] = None) -> Optional[Alert]:
        """Crear nueva alerta."""
        # Verificar cooldown
        alert_key = f"{component}:{title}"
        current_time = time.time()
        
        if alert_key in self.recent_alerts:
            last_time = self.recent_alerts[alert_key]
            if current_time - last_time < self.alert_cooldown_seconds:
                return None  # Alerta en cooldown
        
        # Crear alerta
        alert_id = f"alert_{int(current_time * 1000)}"
        alert = Alert(
            id=alert_id,
            timestamp=current_time,
            severity=severity,
            category=category,
            title=title,
            message=message,
            component=component,
            metadata=metadata or {}
        )
        
        # Guardar en DB
        self._persist_alert(alert)
        
        # Registrar en cooldown
        self.recent_alerts[alert_key] = current_time
        
        # Notificar handlers
        for handler in self.alert_handlers:
            try:
                handler(alert)
            except Exception:
                pass
        
        return alert
    
    def _persist_alert(self, alert: Alert):
        """Persistir alerta en base de datos."""
        try:
            with sqlite3.connect(str(self.db_path)) as conn:
                conn.execute("""
                    INSERT INTO alerts 
                    (id, timestamp, severity, category, title, message, component, acknowledged, resolved, metadata)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    alert.id,
                    alert.timestamp,
                    alert.severity.value,
                    alert.category.value,
                    alert.title,
                    alert.message,
                    alert.component,
                    int(alert.acknowledged),
                    int(alert.resolved),
                    json.dumps(alert.metadata)
                ))
                conn.commit()
                
                # Limpiar alertas antiguas si es necesario
                self._cleanup_old_alerts(conn)
                
        except Exception as e:
            print(f"Failed to persist alert: {e}")
    
    def _cleanup_old_alerts(self, conn: sqlite3.Connection):
        """Limpiar alertas antiguas si excedemos el máximo."""
        try:
            cursor = conn.execute("SELECT COUNT(*) FROM alerts")
            count = cursor.fetchone()[0]
            
            if count > self.max_alerts:
                to_delete = count - self.max_alerts
                conn.execute("""
                    DELETE FROM alerts 
                    WHERE id IN (
                        SELECT id FROM alerts 
                        ORDER BY timestamp ASC 
                        LIMIT ?
                    )
                """, (to_delete,))
                conn.commit()
        except Exception:
            pass
    
    def acknowledge_alert(self, alert_id: str) -> bool:
        """Marcar alerta como reconocida."""
        try:
            with sqlite3.connect(str(self.db_path)) as conn:
                cursor = conn.execute(
                    "UPDATE alerts SET acknowledged = 1 WHERE id = ?",
                    (alert_id,)
                )
                conn.commit()
                return cursor.rowcount > 0
        except Exception:
            return False
    
    def resolve_alert(self, alert_id: str) -> bool:
        """Marcar alerta como resuelta."""
        try:
            with sqlite3.connect(str(self.db_path)) as conn:
                cursor = conn.execute(
                    "UPDATE alerts SET resolved = 1 WHERE id = ?",
                    (alert_id,)
                )
                conn.commit()
                return cursor.rowcount > 0
        except Exception:
            return False
    
    def get_alerts(self, severity: Optional[AlertSeverity] = None,
                   category: Optional[AlertCategory] = None,
                   acknowledged: Optional[bool] = None,
                   resolved: Optional[bool] = None,
                   limit: int = 100) -> List[Alert]:
        """Obtener alertas filtradas."""
        try:
            query = "SELECT * FROM alerts WHERE 1=1"
            params = []
            
            if severity:
                query += " AND severity = ?"
                params.append(severity.value)
            
            if category:
                query += " AND category = ?"
                params.append(category.value)
            
            if acknowledged is not None:
                query += " AND acknowledged = ?"
                params.append(int(acknowledged))
            
            if resolved is not None:
                query += " AND resolved = ?"
                params.append(int(resolved))
            
            query += " ORDER BY timestamp DESC LIMIT ?"
            params.append(limit)
            
            with sqlite3.connect(str(self.db_path)) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.execute(query, params)
                rows = cursor.fetchall()
                
                alerts = []
                for row in rows:
                    alert = Alert(
                        id=row['id'],
                        timestamp=row['timestamp'],
                        severity=AlertSeverity(row['severity']),
                        category=AlertCategory(row['category']),
                        title=row['title'],
                        message=row['message'],
                        component=row['component'],
                        acknowledged=bool(row['acknowledged']),
                        resolved=bool(row['resolved']),
                        metadata=json.loads(row['metadata']) if row['metadata'] else {}
                    )
                    alerts.append(alert)
                
                return alerts
                
        except Exception as e:
            print(f"Error fetching alerts: {e}")
            return []
    
    def get_alert_summary(self) -> Dict[str, Any]:
        """Obtener resumen de alertas."""
        try:
            with sqlite3.connect(str(self.db_path)) as conn:
                # Contar por severidad
                cursor = conn.execute("""
                    SELECT severity, COUNT(*) as count 
                    FROM alerts 
                    WHERE resolved = 0 
                    GROUP BY severity
                """)
                severity_counts = {row[0]: row[1] for row in cursor.fetchall()}
                
                # Contar por categoría
                cursor = conn.execute("""
                    SELECT category, COUNT(*) as count 
                    FROM alerts 
                    WHERE resolved = 0 
                    GROUP BY category
                """)
                category_counts = {row[0]: row[1] for row in cursor.fetchall()}
                
                # Total activas
                cursor = conn.execute("SELECT COUNT(*) FROM alerts WHERE resolved = 0")
                total_active = cursor.fetchone()[0]
                
                # Total no reconocidas
                cursor = conn.execute("SELECT COUNT(*) FROM alerts WHERE acknowledged = 0 AND resolved = 0")
                total_unacknowledged = cursor.fetchone()[0]
                
                return {
                    'total_active': total_active,
                    'total_unacknowledged': total_unacknowledged,
                    'by_severity': severity_counts,
                    'by_category': category_counts,
                    'monitoring_active': self.monitoring_active
                }
                
        except Exception:
            return {
                'total_active': 0,
                'total_unacknowledged': 0,
                'by_severity': {},
                'by_category': {},
                'monitoring_active': self.monitoring_active
            }
    
    def register_alert_handler(self, handler: Callable[[Alert], None]):
        """Registrar handler para notificaciones de alertas."""
        self.alert_handlers.append(handler)
    
    def set_threshold(self, threshold_name: str, value: Any):
        """Configurar umbral de alerta."""
        if threshold_name in self.thresholds:
            self.thresholds[threshold_name] = value


# Singleton
_alert_manager_instance = None

def get_alert_manager() -> AlertManager:
    """Obtener instancia singleton del gestor de alertas."""
    global _alert_manager_instance
    if _alert_manager_instance is None:
        _alert_manager_instance = AlertManager()
    return _alert_manager_instance


if __name__ == "__main__":
    print("=== Session 4 - Alert System Demo ===\n")
    
    # Crear gestor de alertas
    alert_mgr = get_alert_manager()
    
    # Crear algunas alertas de demo
    print("Creating demo alerts...")
    
    alert_mgr.create_alert(
        AlertSeverity.INFO,
        AlertCategory.SYSTEM,
        "System Startup",
        "Alert system initialized successfully",
        "demo"
    )
    
    alert_mgr.create_alert(
        AlertSeverity.WARNING,
        AlertCategory.PERFORMANCE,
        "High Memory Usage",
        "Memory usage is above threshold",
        "demo",
        {'memory_mb': 600, 'threshold': 500}
    )
    
    alert_mgr.create_alert(
        AlertSeverity.ERROR,
        AlertCategory.AVAILABILITY,
        "Component Down",
        "One or more components are not responding",
        "demo"
    )
    
    # Mostrar resumen
    summary = alert_mgr.get_alert_summary()
    print(f"\nAlert Summary:")
    print(f"  Total Active: {summary['total_active']}")
    print(f"  Unacknowledged: {summary['total_unacknowledged']}")
    print(f"  By Severity: {summary['by_severity']}")
    
    # Listar alertas
    alerts = alert_mgr.get_alerts(limit=10)
    print(f"\nRecent Alerts ({len(alerts)}):")
    for alert in alerts:
        severity_icon = {
            AlertSeverity.INFO: "ℹ️",
            AlertSeverity.WARNING: "⚠️",
            AlertSeverity.ERROR: "❌",
            AlertSeverity.CRITICAL: "🚨"
        }.get(alert.severity, "⚪")
        
        print(f"  {severity_icon} [{alert.severity.value.upper()}] {alert.title}")
    
    print("\n✅ Alert system demo complete")
