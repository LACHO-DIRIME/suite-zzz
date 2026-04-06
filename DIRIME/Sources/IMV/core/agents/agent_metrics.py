"""
Session 5 - S1: Agent Metrics
Métricas y telemetría para agentes autónomos.

Sprint 5 Session 1 - Task S5-S1-04
LOW_RAM: Persistencia SQLite, agregación eficiente.
"""

import sqlite3
import gc
import time
import logging
from pathlib import Path
from typing import Dict, Any, Optional, List
from dataclasses import dataclass
from datetime import datetime
from collections import defaultdict


@dataclass
class MetricPoint:
    """Punto de métrica individual."""
    timestamp: float
    metric_name: str
    metric_value: float
    metric_type: str  # gauge, counter, histogram
    labels: Dict[str, str]
    agent_id: str


class AgentMetrics:
    """
    Sistema de métricas para agentes.
    
    Responsabilidades:
    - Colectar métricas de performance de agentes
    - Agregar métricas por período de tiempo
    - Exportar métricas para dashboards
    - Alertar sobre umbrales críticos
    
    LOW_RAM: Persistencia en SQLite, caché limitada en memoria.
    """
    
    def __init__(self, db_path: Optional[Path] = None, max_cache_size: int = 1000):
        """
        Inicializar sistema de métricas.
        
        Args:
            db_path: Ruta a base de datos SQLite
            max_cache_size: Tamaño máximo de caché en memoria
        """
        self.db_path = db_path or Path("agents/metrics.db")
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        
        self._cache: List[MetricPoint] = []
        self._max_cache_size = max_cache_size
        
        # Umbrales de alerta
        self._thresholds = {
            "cycle_time_ms": {"warning": 1000, "critical": 5000},
            "error_rate": {"warning": 0.1, "critical": 0.3},
            "memory_mb": {"warning": 100, "critical": 200},
        }
        
        self._init_database()
        logging.info("Agent Metrics inicializado")
        gc.collect()
    
    def _init_database(self) -> None:
        """Inicializar SQLite para métricas."""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        
        # Tabla de métricas crudas
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS metrics_raw (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp REAL,
                agent_id TEXT,
                metric_name TEXT,
                metric_value REAL,
                metric_type TEXT,
                labels TEXT
            )
        """)
        
        # Tabla de métricas agregadas (por hora)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS metrics_hourly (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                hour_timestamp INTEGER,
                agent_id TEXT,
                metric_name TEXT,
                avg_value REAL,
                min_value REAL,
                max_value REAL,
                count INTEGER
            )
        """)
        
        # Índices
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_metrics_time 
            ON metrics_raw(timestamp)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_metrics_agent 
            ON metrics_raw(agent_id, metric_name)
        """)
        
        conn.commit()
        conn.close()
        gc.collect()
    
    def record(
        self,
        agent_id: str,
        metric_name: str,
        metric_value: float,
        metric_type: str = "gauge",
        labels: Optional[Dict[str, str]] = None
    ) -> None:
        """
        Registrar una métrica.
        
        Args:
            agent_id: ID del agente
            metric_name: Nombre de la métrica
            metric_value: Valor numérico
            metric_type: Tipo (gauge, counter, histogram)
            labels: Etiquetas adicionales
        """
        point = MetricPoint(
            timestamp=time.time(),
            metric_name=metric_name,
            metric_value=metric_value,
            metric_type=metric_type,
            labels=labels or {},
            agent_id=agent_id
        )
        
        self._cache.append(point)
        
        # Flush si caché llena
        if len(self._cache) >= self._max_cache_size:
            self._flush_cache()
        
        # Verificar umbrales
        self._check_threshold(agent_id, metric_name, metric_value)
    
    def _flush_cache(self) -> None:
        """Persistir caché a SQLite."""
        if not self._cache:
            return
        
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            
            for point in self._cache:
                cursor.execute(
                    """INSERT INTO metrics_raw 
                       (timestamp, agent_id, metric_name, metric_value, metric_type, labels)
                       VALUES (?, ?, ?, ?, ?, ?)""",
                    (point.timestamp,
                     point.agent_id,
                     point.metric_name,
                     point.metric_value,
                     point.metric_type,
                     str(point.labels))
                )
            
            conn.commit()
            conn.close()
            
            # Limpiar caché
            self._cache = []
            gc.collect()
            
        except Exception as e:
            logging.error(f"Error flush métricas: {e}")
    
    def _check_threshold(self, agent_id: str, metric_name: str, value: float) -> None:
        """Verificar si métrica excede umbrales."""
        if metric_name in self._thresholds:
            thresholds = self._thresholds[metric_name]
            
            if value >= thresholds.get("critical", float('inf')):
                logging.warning(
                    f"🚨 CRITICAL: {agent_id}.{metric_name} = {value}"
                )
            elif value >= thresholds.get("warning", float('inf')):
                logging.warning(
                    f"⚠️ WARNING: {agent_id}.{metric_name} = {value}"
                )
    
    def get_metrics(
        self,
        agent_id: Optional[str] = None,
        metric_name: Optional[str] = None,
        since_seconds: int = 3600,
        limit: int = 1000
    ) -> List[Dict[str, Any]]:
        """
        Obtener métricas históricas.
        
        Args:
            agent_id: Filtrar por agente
            metric_name: Filtrar por nombre
            since_seconds: Desde cuántos segundos atrás
            limit: Límite de resultados
            
        Returns:
            Lista de métricas
        """
        # Flush primero para incluir caché
        self._flush_cache()
        
        cutoff = time.time() - since_seconds
        
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            
            query = """
                SELECT timestamp, agent_id, metric_name, metric_value, metric_type
                FROM metrics_raw
                WHERE timestamp > ?
            """
            params = [cutoff]
            
            if agent_id:
                query += " AND agent_id = ?"
                params.append(agent_id)
            
            if metric_name:
                query += " AND metric_name = ?"
                params.append(metric_name)
            
            query += " ORDER BY timestamp DESC LIMIT ?"
            params.append(limit)
            
            cursor.execute(query, params)
            rows = cursor.fetchall()
            conn.close()
            
            return [
                {
                    "timestamp": row[0],
                    "agent_id": row[1],
                    "metric_name": row[2],
                    "metric_value": row[3],
                    "metric_type": row[4]
                }
                for row in rows
            ]
            
        except Exception as e:
            logging.error(f"Error obteniendo métricas: {e}")
            return []
    
    def get_summary(
        self,
        agent_id: str,
        since_seconds: int = 3600
    ) -> Dict[str, Any]:
        """
        Obtener resumen de métricas de un agente.
        
        Args:
            agent_id: ID del agente
            since_seconds: Período de tiempo
            
        Returns:
            Resumen estadístico
        """
        metrics = self.get_metrics(agent_id=agent_id, since_seconds=since_seconds)
        
        if not metrics:
            return {"agent_id": agent_id, "data_points": 0}
        
        # Agrupar por nombre de métrica
        by_name = defaultdict(list)
        for m in metrics:
            by_name[m["metric_name"]].append(m["metric_value"])
        
        summary = {
            "agent_id": agent_id,
            "period_seconds": since_seconds,
            "data_points": len(metrics),
            "metrics": {}
        }
        
        for name, values in by_name.items():
            summary["metrics"][name] = {
                "count": len(values),
                "avg": sum(values) / len(values),
                "min": min(values),
                "max": max(values),
                "last": values[0]  # Más reciente
            }
        
        return summary
    
    def get_all_agents_summary(self, since_seconds: int = 3600) -> Dict[str, Any]:
        """
        Obtener resumen de todos los agentes.
        
        Returns:
            Resumen por agente
        """
        self._flush_cache()
        
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            
            cutoff = time.time() - since_seconds
            
            cursor.execute(
                """SELECT DISTINCT agent_id FROM metrics_raw WHERE timestamp > ?""",
                (cutoff,)
            )
            agent_ids = [row[0] for row in cursor.fetchall()]
            conn.close()
            
            summary = {
                "period_seconds": since_seconds,
                "total_agents": len(agent_ids),
                "agents": {}
            }
            
            for agent_id in agent_ids:
                summary["agents"][agent_id] = self.get_summary(agent_id, since_seconds)
            
            return summary
            
        except Exception as e:
            logging.error(f"Error obteniendo resumen: {e}")
            return {}
    
    def aggregate_hourly(self) -> bool:
        """
        Agregar métricas por hora.
        
        Returns:
            True si se agregó exitosamente
        """
        try:
            self._flush_cache()
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            
            # Obtener métricas no agregadas
            cursor.execute(
                """SELECT 
                    CAST(timestamp / 3600 AS INTEGER) as hour,
                    agent_id,
                    metric_name,
                    AVG(metric_value),
                    MIN(metric_value),
                    MAX(metric_value),
                    COUNT(*)
                FROM metrics_raw
                WHERE timestamp > ?
                GROUP BY hour, agent_id, metric_name""",
                (time.time() - 86400,)  # Últimas 24h
            )
            
            rows = cursor.fetchall()
            
            for row in rows:
                cursor.execute(
                    """INSERT OR REPLACE INTO metrics_hourly
                       (hour_timestamp, agent_id, metric_name, avg_value, min_value, max_value, count)
                       VALUES (?, ?, ?, ?, ?, ?, ?)""",
                    row
                )
            
            conn.commit()
            conn.close()
            gc.collect()
            
            logging.info(f"Agregadas {len(rows)} métricas horarias")
            return True
            
        except Exception as e:
            logging.error(f"Error agregando métricas: {e}")
            return False
    
    def export_prometheus_format(self, since_seconds: int = 300) -> str:
        """
        Exportar métricas en formato Prometheus.
        
        Args:
            since_seconds: Período de tiempo
            
        Returns:
            String en formato Prometheus
        """
        metrics = self.get_metrics(since_seconds=since_seconds)
        
        lines = []
        lines.append("# SUITE SOBERANA Agent Metrics")
        lines.append(f"# Generated: {datetime.now().isoformat()}")
        lines.append("")
        
        # Agrupar por nombre
        by_name = defaultdict(list)
        for m in metrics:
            by_name[m["metric_name"]].append(m)
        
        for name, points in by_name.items():
            lines.append(f"# TYPE {name} gauge")
            for point in points:
                labels = f'agent_id="{point["agent_id"]}"'
                lines.append(
                    f'{name}{{{labels}}} {point["metric_value"]} {int(point["timestamp"] * 1000)}'
                )
            lines.append("")
        
        return "\n".join(lines)


def create_metrics_collector(db_path: Optional[Path] = None) -> AgentMetrics:
    """Factory function para crear colector de métricas."""
    return AgentMetrics(db_path)


# Validación
if __name__ == "__main__":
    print("📊 Agent Metrics - SUITE SOBERANA")
    print("=" * 50)
    
    metrics = create_metrics_collector()
    
    # Registrar métricas de prueba
    metrics.record("security_agent", "cycle_time_ms", 450.5)
    metrics.record("security_agent", "errors_total", 0, "counter")
    metrics.record("security_agent", "memory_mb", 45.2)
    
    # Obtener resumen
    summary = metrics.get_summary("security_agent")
    print(f"\nResumen de métricas:")
    print(summary)
    
    print("\n✅ Agent Metrics listo")
