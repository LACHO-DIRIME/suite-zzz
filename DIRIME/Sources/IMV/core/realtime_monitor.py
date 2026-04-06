"""
Session 4 - Real-Time Monitoring System
Sistema de monitoreo en tiempo real para SUITE SOBERANA
"""

import time
import threading
import json
from datetime import datetime
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, asdict
from pathlib import Path
import sqlite3


@dataclass
class MetricSnapshot:
    """Snapshot de métricas en un punto de tiempo."""
    timestamp: float
    foundation_score: int
    social_components_active: int
    crypto_seats_active: int
    memory_usage_mb: float
    agents_loaded: int
    agents_active_sessions: int
    api_requests_total: int
    api_errors_total: int
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class RealTimeMonitor:
    """
    Sistema de monitoreo en tiempo real para Session 4.
    Monitorea todos los componentes críticos del sistema.
    """
    
    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = db_path or Path("RUNTIME/monitoring.db")
        self.monitoring_active = False
        self.monitor_thread = None
        self.snapshot_interval = 30  # segundos
        self.metrics_history: List[MetricSnapshot] = []
        self.max_history = 1000  # máximo snapshots en memoria
        
        # Estadísticas acumuladas
        self.stats = {
            'api_requests': 0,
            'api_errors': 0,
            'component_activations': 0,
            'agent_executions': 0,
            'start_time': time.time()
        }
        
        self._init_database()
    
    def _init_database(self):
        """Inicializar base de datos de monitoreo."""
        with sqlite3.connect(str(self.db_path)) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS metrics_snapshots (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp REAL NOT NULL,
                    foundation_score INTEGER,
                    social_components_active INTEGER,
                    crypto_seats_active INTEGER,
                    memory_usage_mb REAL,
                    agents_loaded INTEGER,
                    agents_active_sessions INTEGER,
                    api_requests_total INTEGER,
                    api_errors_total INTEGER
                )
            """)
            
            conn.execute("""
                CREATE TABLE IF NOT EXISTS system_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp REAL NOT NULL,
                    event_type TEXT NOT NULL,
                    component TEXT,
                    message TEXT,
                    severity TEXT
                )
            """)
            
            conn.commit()
    
    def start_monitoring(self):
        """Iniciar monitoreo en tiempo real."""
        if self.monitoring_active:
            return
        
        self.monitoring_active = True
        self.monitor_thread = threading.Thread(target=self._monitoring_loop, daemon=True)
        self.monitor_thread.start()
        
        self._log_event("monitoring_started", "system", "Real-time monitoring activated", "INFO")
    
    def stop_monitoring(self):
        """Detener monitoreo."""
        self.monitoring_active = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=5)
        
        self._log_event("monitoring_stopped", "system", "Real-time monitoring stopped", "INFO")
    
    def _monitoring_loop(self):
        """Loop principal de monitoreo."""
        while self.monitoring_active:
            try:
                # Capturar snapshot
                snapshot = self._capture_snapshot()
                
                # Guardar en memoria
                self.metrics_history.append(snapshot)
                if len(self.metrics_history) > self.max_history:
                    self.metrics_history.pop(0)
                
                # Persistir en DB
                self._persist_snapshot(snapshot)
                
                # Verificar alertas
                self._check_alerts(snapshot)
                
            except Exception as e:
                self._log_event("monitoring_error", "system", f"Error: {str(e)[:80]}", "ERROR")
            
            time.sleep(self.snapshot_interval)
    
    def _capture_snapshot(self) -> MetricSnapshot:
        """Capturar snapshot actual de métricas."""
        try:
            # Importar componentes
            from IMV.core.foundation import verify_sovereign_conditions_complete
            from IMV.core.social_components import SocialComponentsRegistry
            from IMV.core.crypto_seats import CryptoSeatsRegistry
            from IMV.core.agent_loader import AgentLoaderRegistry
            import psutil
            
            # Foundation score
            foundation_result = verify_sovereign_conditions_complete('social')
            foundation_score = foundation_result.get('score', 0)
            
            # Social components
            social_registry = SocialComponentsRegistry.get()
            social_status = social_registry.status_report()
            social_active = social_status['active_components']
            
            # Crypto seats
            crypto_registry = CryptoSeatsRegistry.get()
            crypto_status = crypto_registry.status_report()
            crypto_active = crypto_status['active_seats']
            
            # Memory usage
            process = psutil.Process()
            memory_mb = process.memory_info().rss / 1024 / 1024
            
            # Agent stats
            agent_registry = AgentLoaderRegistry.get()
            agent_loader = agent_registry.get_loader()
            agents_loaded = len(agent_loader.loaded_agents)
            agents_sessions = len(agent_loader.active_sessions)
            
            return MetricSnapshot(
                timestamp=time.time(),
                foundation_score=foundation_score,
                social_components_active=social_active,
                crypto_seats_active=crypto_active,
                memory_usage_mb=memory_mb,
                agents_loaded=agents_loaded,
                agents_active_sessions=agents_sessions,
                api_requests_total=self.stats['api_requests'],
                api_errors_total=self.stats['api_errors']
            )
            
        except Exception as e:
            # Retornar snapshot con valores por defecto si hay error
            return MetricSnapshot(
                timestamp=time.time(),
                foundation_score=0,
                social_components_active=0,
                crypto_seats_active=0,
                memory_usage_mb=0,
                agents_loaded=0,
                agents_active_sessions=0,
                api_requests_total=self.stats['api_requests'],
                api_errors_total=self.stats['api_errors']
            )
    
    def _persist_snapshot(self, snapshot: MetricSnapshot):
        """Persistir snapshot en base de datos."""
        try:
            with sqlite3.connect(str(self.db_path)) as conn:
                conn.execute("""
                    INSERT INTO metrics_snapshots 
                    (timestamp, foundation_score, social_components_active, crypto_seats_active,
                     memory_usage_mb, agents_loaded, agents_active_sessions,
                     api_requests_total, api_errors_total)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    snapshot.timestamp,
                    snapshot.foundation_score,
                    snapshot.social_components_active,
                    snapshot.crypto_seats_active,
                    snapshot.memory_usage_mb,
                    snapshot.agents_loaded,
                    snapshot.agents_active_sessions,
                    snapshot.api_requests_total,
                    snapshot.api_errors_total
                ))
                conn.commit()
        except Exception:
            pass
    
    def _check_alerts(self, snapshot: MetricSnapshot):
        """Verificar condiciones de alerta."""
        alerts = []
        
        # Alerta: Foundation score bajo
        if snapshot.foundation_score < 80:
            alerts.append(("low_foundation_score", f"Score: {snapshot.foundation_score}", "WARNING"))
        
        # Alerta: Componentes sociales inactivos
        if snapshot.social_components_active < 5:
            alerts.append(("social_components_down", f"Only {snapshot.social_components_active}/5 active", "ERROR"))
        
        # Alerta: Crypto seats inactivos
        if snapshot.crypto_seats_active < 8:
            alerts.append(("crypto_seats_down", f"Only {snapshot.crypto_seats_active}/8 active", "ERROR"))
        
        # Alerta: Memory usage alto
        if snapshot.memory_usage_mb > 500:
            alerts.append(("high_memory_usage", f"Memory: {snapshot.memory_usage_mb:.1f} MB", "WARNING"))
        
        # Alerta: Errores de API elevados
        if snapshot.api_errors_total > 100:
            alerts.append(("high_api_errors", f"Errors: {snapshot.api_errors_total}", "WARNING"))
        
        # Log alerts
        for alert_type, message, severity in alerts:
            self._log_event(alert_type, "system", message, severity)
    
    def _log_event(self, event_type: str, component: str, message: str, severity: str = "INFO"):
        """Log de evento de sistema."""
        try:
            with sqlite3.connect(str(self.db_path)) as conn:
                conn.execute("""
                    INSERT INTO system_events (timestamp, event_type, component, message, severity)
                    VALUES (?, ?, ?, ?, ?)
                """, (time.time(), event_type, component, message, severity))
                conn.commit()
        except Exception:
            pass
    
    def record_api_request(self, success: bool = True):
        """Registrar request de API."""
        self.stats['api_requests'] += 1
        if not success:
            self.stats['api_errors'] += 1
    
    def record_component_activation(self):
        """Registrar activación de componente."""
        self.stats['component_activations'] += 1
    
    def record_agent_execution(self):
        """Registrar ejecución de agente."""
        self.stats['agent_executions'] += 1
    
    def get_current_metrics(self) -> Dict[str, Any]:
        """Obtener métricas actuales."""
        if self.metrics_history:
            latest = self.metrics_history[-1]
            return {
                'timestamp': latest.timestamp,
                'foundation_score': latest.foundation_score,
                'social_components_active': latest.social_components_active,
                'crypto_seats_active': latest.crypto_seats_active,
                'memory_usage_mb': latest.memory_usage_mb,
                'agents_loaded': latest.agents_loaded,
                'agents_active_sessions': latest.agents_active_sessions,
                'api_requests_total': latest.api_requests_total,
                'api_errors_total': latest.api_errors_total,
                'uptime_seconds': time.time() - self.stats['start_time']
            }
        return {}
    
    def get_metrics_history(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Obtener historial de métricas."""
        return [s.to_dict() for s in self.metrics_history[-limit:]]
    
    def get_system_health(self) -> Dict[str, Any]:
        """Obtener estado de salud del sistema."""
        metrics = self.get_current_metrics()
        
        if not metrics:
            return {'status': 'unknown', 'health_percentage': 0}
        
        # Calcular health percentage
        health_score = 100
        
        if metrics.get('foundation_score', 0) < 90:
            health_score -= 10
        if metrics.get('social_components_active', 5) < 5:
            health_score -= 20
        if metrics.get('crypto_seats_active', 8) < 8:
            health_score -= 20
        if metrics.get('memory_usage_mb', 0) > 500:
            health_score -= 10
        
        status = 'healthy' if health_score >= 80 else 'degraded' if health_score >= 50 else 'critical'
        
        return {
            'status': status,
            'health_percentage': health_score,
            'metrics': metrics,
            'checks': {
                'foundation_healthy': metrics.get('foundation_score', 0) >= 90,
                'social_healthy': metrics.get('social_components_active', 0) >= 5,
                'crypto_healthy': metrics.get('crypto_seats_active', 0) >= 8,
                'memory_healthy': metrics.get('memory_usage_mb', 0) < 500
            }
        }
    
    def generate_report(self) -> Dict[str, Any]:
        """Generar reporte completo de monitoreo."""
        health = self.get_system_health()
        metrics = self.get_current_metrics()
        
        return {
            'report_timestamp': time.time(),
            'system_health': health,
            'current_metrics': metrics,
            'statistics': self.stats,
            'uptime_hours': (time.time() - self.stats['start_time']) / 3600,
            'monitoring_active': self.monitoring_active,
            'snapshot_interval': self.snapshot_interval,
            'history_size': len(self.metrics_history)
        }


# Singleton instance
_monitor_instance = None

def get_monitor() -> RealTimeMonitor:
    """Obtener instancia singleton del monitor."""
    global _monitor_instance
    if _monitor_instance is None:
        _monitor_instance = RealTimeMonitor()
    return _monitor_instance


if __name__ == "__main__":
    # Demo de uso
    print("=== Session 4 - Real-Time Monitor Demo ===")
    
    monitor = get_monitor()
    monitor.start_monitoring()
    
    print("Monitoring started...")
    
    # Simular actividad
    for i in range(3):
        time.sleep(2)
        metrics = monitor.get_current_metrics()
        print(f"\nSnapshot {i+1}:")
        print(f"  Foundation Score: {metrics.get('foundation_score', 'N/A')}")
        print(f"  Social Components: {metrics.get('social_components_active', 'N/A')}")
        print(f"  Crypto Seats: {metrics.get('crypto_seats_active', 'N/A')}")
        print(f"  Memory: {metrics.get('memory_usage_mb', 0):.2f} MB")
    
    # Health check
    health = monitor.get_system_health()
    print(f"\nSystem Health: {health['status']} ({health['health_percentage']}%)")
    
    monitor.stop_monitoring()
    print("\n✅ Monitoring demo complete")
