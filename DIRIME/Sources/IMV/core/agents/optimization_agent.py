"""
Session 5 - S1: Optimization Agent
Agente autónomo de optimización de recursos con LLM.

Sprint 5 Session 1 - Tasks 17-24
Analiza métricas de sistema y sugiere/aplica optimizaciones.

Features:
- Monitoreo de CPU, memoria, disco vía psutil y RealtimeMonitor
- Detección de cuellos de botella con umbrales configurables
- Análisis LLM para recomendaciones de optimización
- Aplicación automática de optimizaciones (confidence > 0.8)
- Integración con RealtimeMonitor para métricas en tiempo real
- Persistencia SQLite de historial de optimizaciones
- Gestión de memoria LOW_RAM (GC forzado, lazy init)

Usage:
    agent = create_optimization_agent()
    
    # Ejecutar un ciclo de análisis y optimización
    result = agent.run_cycle()
    
    # Ver historial de optimizaciones
    history = agent.get_optimization_history()
    
    # Acceder a métricas del sistema
    metrics = agent._collect_system_metrics()

LOW_RAM: Persistencia SQLite, lazy init de LLM, GC forzado.
RealtimeMonitor: Integración para métricas de la suite.
"""

import sqlite3
import gc
import time
import logging
import json
from pathlib import Path
from typing import Dict, Any, Optional, List, Tuple
from datetime import datetime

from IMV.core.agents.base_agent import BaseAgent, AgentStatus, AgentObservation, AgentAction
from IMV.core.llm_service import LLMService
from IMV.core.realtime_monitor import RealTimeMonitor, get_monitor


class OptimizationAgent(BaseAgent):
    """
    Agente de optimización de recursos.
    
    Sprint 5 Session 1 - Task S5-S1-17, S5-S1-20
    Integrado con RealtimeMonitor para métricas en tiempo real.
    
    Responsabilidades:
    - Monitorear uso de CPU, memoria, disco (vía RealtimeMonitor)
    - Detectar cuellos de botella
    - Sugerir optimizaciones vía LLM
    - Aplicar optimizaciones automáticas (cuando confidence > 0.8)
    
    LOW_RAM: Persistencia SQLite, lazy init LLM.
    """
    
    agent_id: str = "optimization_agent"
    
    def __init__(self, db_dir: Optional[Path] = None):
        """Inicializar agente de optimización."""
        super().__init__(db_dir)
        
        # Historial de métricas
        self._metrics_history: List[Dict[str, Any]] = []
        self._max_history_size = 100
        
        # Umbrales de optimización
        self.thresholds = {
            "cpu_critical": 90.0,
            "cpu_warning": 75.0,
            "memory_critical": 85.0,
            "memory_warning": 70.0,
            "disk_critical": 90.0,
            "disk_warning": 80.0,
        }
        
        # Optimizaciones aplicadas
        self._optimizations_applied: List[Dict[str, Any]] = []
        
        # RealtimeMonitor integration (S5-S1-20)
        self._realtime_monitor: Optional[RealTimeMonitor] = None
        
        # Inicializar tablas específicas
        self._init_optimization_tables()
        
        logging.info(f"[{self.agent_id}] Optimization Agent inicializado (con RealtimeMonitor)")
        gc.collect()
    
    def _init_optimization_tables(self) -> None:
        """Inicializar tablas específicas de optimización."""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        
        # Tabla de métricas de sistema
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS system_metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp REAL,
                cpu_percent REAL,
                memory_percent REAL,
                disk_percent REAL,
                memory_available_mb REAL,
                load_avg_1m REAL
            )
        """)
        
        # Tabla de optimizaciones sugeridas
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS optimization_suggestions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp REAL,
                resource_type TEXT,
                current_value REAL,
                suggested_action TEXT,
                expected_improvement TEXT,
                confidence REAL,
                applied INTEGER DEFAULT 0,
                result TEXT
            )
        """)
        
        conn.commit()
        conn.close()
        gc.collect()
    
    def _get_realtime_monitor(self) -> RealTimeMonitor:
        """Obtener RealtimeMonitor (lazy initialization)."""
        if self._realtime_monitor is None:
            try:
                self._realtime_monitor = get_monitor()
            except Exception as e:
                logging.warning(f"[{self.agent_id}] No se pudo conectar a RealtimeMonitor: {e}")
        return self._realtime_monitor
    
    def _get_realtime_metrics(self) -> Optional[Dict[str, Any]]:
        """Obtener métricas en tiempo real del RealtimeMonitor."""
        try:
            monitor = self._get_realtime_monitor()
            if monitor and hasattr(monitor, 'get_latest_snapshot'):
                snapshot = monitor.get_latest_snapshot()
                if snapshot:
                    return {
                        "timestamp": snapshot.timestamp,
                        "foundation_score": snapshot.foundation_score,
                        "social_components_active": snapshot.social_components_active,
                        "crypto_seats_active": snapshot.crypto_seats_active,
                        "memory_usage_mb": snapshot.memory_usage_mb,
                        "agents_loaded": snapshot.agents_loaded,
                        "agents_active_sessions": snapshot.agents_active_sessions,
                        "api_requests_total": snapshot.api_requests_total,
                        "api_errors_total": snapshot.api_errors_total
                    }
        except Exception as e:
            logging.debug(f"[{self.agent_id}] Error obteniendo métricas RealtimeMonitor: {e}")
        return None
    
    def _gather_context(self) -> Dict[str, Any]:
        """Recolectar métricas del sistema."""
        context = super()._gather_context()
        
        try:
            # 1. Obtener métricas locales del sistema
            metrics = self._collect_system_metrics()
            
            # 2. Obtener métricas del RealtimeMonitor (Task S5-S1-20)
            realtime_metrics = self._get_realtime_metrics()
            if realtime_metrics:
                metrics["realtime_monitor"] = realtime_metrics
                # Enriquecer métricas con datos de RealtimeMonitor
                if realtime_metrics.get("memory_usage_mb"):
                    metrics["memory_suite_mb"] = realtime_metrics["memory_usage_mb"]
            
            # Guardar en historial
            self._metrics_history.append(metrics)
            if len(self._metrics_history) > self._max_history_size:
                self._metrics_history.pop(0)
            
            # Persistir en DB
            self._persist_metrics(metrics)
            
            context["system_metrics"] = metrics
            context["metrics_history"] = self._metrics_history[-10:]  # Últimas 10
            context["optimization_count"] = len(self._optimizations_applied)
            
        except Exception as e:
            logging.error(f"[{self.agent_id}] Error recolectando métricas: {e}")
            context["system_metrics"] = {"error": str(e)}
        
        return context
    
    def _collect_system_metrics(self) -> Dict[str, Any]:
        """Colectar métricas actuales del sistema."""
        metrics = {
            "timestamp": time.time(),
            "cpu_percent": 0.0,
            "memory_percent": 0.0,
            "disk_percent": 0.0,
            "memory_available_mb": 0.0,
            "load_avg_1m": 0.0
        }
        
        try:
            import psutil
            
            metrics["cpu_percent"] = psutil.cpu_percent(interval=0.1)
            
            mem = psutil.virtual_memory()
            metrics["memory_percent"] = mem.percent
            metrics["memory_available_mb"] = mem.available / (1024 * 1024)
            
            disk = psutil.disk_usage('/')
            metrics["disk_percent"] = disk.percent
            
            load_avg = psutil.getloadavg()
            metrics["load_avg_1m"] = load_avg[0] if load_avg else 0.0
            
        except Exception as e:
            logging.warning(f"[{self.agent_id}] No se pudo obtener métricas psutil: {e}")
        
        return metrics
    
    def _persist_metrics(self, metrics: Dict[str, Any]) -> None:
        """Persistir métricas en SQLite."""
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            cursor.execute(
                """INSERT INTO system_metrics 
                   (timestamp, cpu_percent, memory_percent, disk_percent, 
                    memory_available_mb, load_avg_1m)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (metrics["timestamp"],
                 metrics["cpu_percent"],
                 metrics["memory_percent"],
                 metrics["disk_percent"],
                 metrics["memory_available_mb"],
                 metrics["load_avg_1m"])
            )
            conn.commit()
            conn.close()
            gc.collect()
        except Exception as e:
            logging.error(f"[{self.agent_id}] Error persistiendo métricas: {e}")
    
    def analyze(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analizar métricas y detectar oportunidades de optimización.
        
        Sprint 5 Session 1 - Task S5-S1-18
        """
        try:
            metrics = context.get("system_metrics", {})
            history = context.get("metrics_history", [])
            
            # Detectar problemas sin LLM primero (rápido)
            issues = self._detect_issues(metrics)
            
            # Si hay problemas, consultar LLM para recomendaciones
            if issues:
                llm = self._get_llm()
                
                prompt = f"""Analiza las siguientes métricas de sistema y sugiere optimizaciones:

Métricas Actuales:
- CPU: {metrics.get('cpu_percent', 0):.1f}%
- Memoria: {metrics.get('memory_percent', 0):.1f}% ({metrics.get('memory_available_mb', 0):.0f} MB libre)
- Disco: {metrics.get('disk_percent', 0):.1f}%
- Load Average (1m): {metrics.get('load_avg_1m', 0):.2f}

Problemas Detectados:
{chr(10).join(f"- {issue}" for issue in issues)}

Sugerencias de optimización (LOW_RAM compliant):
1. Prioriza liberación de memoria si > 80%
2. Sugiere limpieza de caché si disco > 85%
3. Recomienda ajustes de procesos si CPU > 90%

Responde en JSON:
{{
    "has_issues": true,
    "priority": "high|medium|low",
    "recommendations": [
        {{
            "action": "nombre de la acción",
            "resource": "cpu|memory|disk",
            "expected_improvement": "descripción",
            "confidence": 0.0-1.0,
            "auto_apply": true|false
        }}
    ],
    "summary": "resumen ejecutivo"
}}"""
                
                response = llm.generate(prompt, use_cache=True)
                
                if response.success:
                    try:
                        analysis = json.loads(response.content)
                        analysis["llm_provider"] = response.provider.value
                        analysis["issues_detected"] = issues
                        return analysis
                    except json.JSONDecodeError:
                        pass
            
            # Sin problemas o LLM falló
            return {
                "has_issues": len(issues) > 0,
                "priority": "low" if not issues else "medium",
                "issues_detected": issues,
                "recommendations": [],
                "summary": "Sistema funcionando dentro de parámetros normales" if not issues else f"Problemas: {', '.join(issues)}"
            }
            
        except Exception as e:
            logging.error(f"[{self.agent_id}] Error en análisis: {e}")
            return {
                "has_issues": False,
                "priority": "low",
                "error": str(e),
                "recommendations": []
            }
    
    def _detect_issues(self, metrics: Dict[str, Any]) -> List[str]:
        """Detectar problemas basados en umbrales."""
        issues = []
        
        cpu = metrics.get("cpu_percent", 0)
        memory = metrics.get("memory_percent", 0)
        disk = metrics.get("disk_percent", 0)
        
        if cpu >= self.thresholds["cpu_critical"]:
            issues.append(f"CPU crítico: {cpu:.1f}%")
        elif cpu >= self.thresholds["cpu_warning"]:
            issues.append(f"CPU alto: {cpu:.1f}%")
        
        if memory >= self.thresholds["memory_critical"]:
            issues.append(f"Memoria crítica: {memory:.1f}%")
        elif memory >= self.thresholds["memory_warning"]:
            issues.append(f"Memoria alta: {memory:.1f}%")
        
        if disk >= self.thresholds["disk_critical"]:
            issues.append(f"Disco crítico: {disk:.1f}%")
        elif disk >= self.thresholds["disk_warning"]:
            issues.append(f"Disco alto: {disk:.1f}%")
        
        return issues
    
    def act(self, analysis: Dict[str, Any]) -> AgentAction:
        """
        Ejecutar optimizaciones basadas en análisis.
        
        Sprint 5 Session 1 - Task S5-S1-19
        """
        recommendations = analysis.get("recommendations", [])
        priority = analysis.get("priority", "low")
        
        actions_taken = []
        optimizations_applied = []
        
        for rec in recommendations:
            confidence = rec.get("confidence", 0.0)
            auto_apply = rec.get("auto_apply", False)
            
            # Solo aplicar automáticamente si confidence > 0.8
            if confidence >= 0.8 and auto_apply:
                action_type = rec.get("action", "unknown")
                resource = rec.get("resource", "unknown")
                
                # Ejecutar optimización
                result = self._apply_optimization(action_type, resource)
                
                if result["success"]:
                    optimizations_applied.append({
                        "action": action_type,
                        "resource": resource,
                        "timestamp": time.time(),
                        "result": result
                    })
                    actions_taken.append(f"applied_{action_type}")
                else:
                    actions_taken.append(f"failed_{action_type}")
                
                # Persistir
                self._persist_optimization(rec, result["success"], result)
            else:
                # Solo sugerir, no aplicar
                actions_taken.append(f"suggested_{rec.get('action', 'unknown')}")
                self._persist_optimization(rec, False, None)
        
        # Determinar tipo de acción
        if optimizations_applied:
            action_type = "optimization_applied"
        elif recommendations:
            action_type = "optimization_suggested"
        else:
            action_type = "monitoring"
        
        action = AgentAction(
            action_type=action_type,
            target="system_resources",
            parameters={
                "optimizations_count": len(optimizations_applied),
                "suggestions_count": len(recommendations),
                "actions": actions_taken
            },
            timestamp=time.time(),
            llm_reasoning=analysis.get("summary", ""),
            confidence=max([r.get("confidence", 0.0) for r in recommendations], default=0.0),
            executed=len(optimizations_applied) > 0,
            result={
                "applied": len(optimizations_applied),
                "suggested": len(recommendations),
                "optimizations": optimizations_applied
            }
        )
        
        # Actualizar historial
        self._optimizations_applied.extend(optimizations_applied)
        
        return action
    
    def _apply_optimization(self, action_type: str, resource: str) -> Dict[str, Any]:
        """Aplicar una optimización específica."""
        result = {"success": False, "message": "Unknown action"}
        
        try:
            if action_type == "clear_cache":
                gc.collect()
                result = {"success": True, "message": "Garbage collection executed"}
                
            elif action_type == "reduce_memory":
                gc.collect()
                # Liberar caché de LLM si existe
                if hasattr(self, '_llm') and self._llm:
                    try:
                        self._llm._clear_cache_if_needed()
                    except:
                        pass
                result = {"success": True, "message": "Memory optimization attempted"}
                
            elif action_type == "log_rotation":
                # Sugerir rotación de logs (no implementar directamente)
                result = {"success": True, "message": "Log rotation suggested"}
                
            else:
                result = {"success": False, "message": f"Action {action_type} not implemented"}
                
        except Exception as e:
            result = {"success": False, "message": str(e)}
        
        return result
    
    def _persist_optimization(self, recommendation: Dict, applied: bool, result: Any) -> None:
        """Persistir sugerencia de optimización."""
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            cursor.execute(
                """INSERT INTO optimization_suggestions 
                   (timestamp, resource_type, current_value, suggested_action, 
                    expected_improvement, confidence, applied, result)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (time.time(),
                 recommendation.get("resource", "unknown"),
                 0,  # current_value would need to be passed separately
                 recommendation.get("action", ""),
                 recommendation.get("expected_improvement", ""),
                 recommendation.get("confidence", 0.0),
                 int(applied),
                 json.dumps(result) if result else None)
            )
            conn.commit()
            conn.close()
            gc.collect()
        except Exception as e:
            logging.error(f"[{self.agent_id}] Error persistiendo optimización: {e}")
    
    def get_optimization_history(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Obtener historial de optimizaciones."""
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            cursor.execute(
                """SELECT timestamp, resource_type, suggested_action, 
                          expected_improvement, confidence, applied, result
                   FROM optimization_suggestions
                   ORDER BY timestamp DESC
                   LIMIT ?""",
                (limit,)
            )
            rows = cursor.fetchall()
            conn.close()
            
            return [
                {
                    "timestamp": row[0],
                    "resource": row[1],
                    "action": row[2],
                    "expected_improvement": row[3],
                    "confidence": row[4],
                    "applied": bool(row[5]),
                    "result": row[6]
                }
                for row in rows
            ]
        except Exception as e:
            logging.error(f"[{self.agent_id}] Error obteniendo historial: {e}")
            return []


def create_optimization_agent(db_dir: Optional[Path] = None) -> OptimizationAgent:
    """Factory function para crear OptimizationAgent."""
    return OptimizationAgent(db_dir)


# Validación
if __name__ == "__main__":
    print("⚡ Optimization Agent - SUITE SOBERANA")
    print("=" * 50)
    
    agent = create_optimization_agent()
    
    print(f"\nEstado del agente:")
    status = agent.get_status()
    for key, value in status.items():
        print(f"  {key}: {value}")
    
    print("\n✅ Optimization Agent listo")
    print("\nUso:")
    print("  from IMV.core.agents.optimization_agent import create_optimization_agent")
    print("  agent = create_optimization_agent()")
    print("  result = agent.run_cycle()")
