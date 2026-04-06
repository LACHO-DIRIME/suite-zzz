"""
Session 5 - S1: Security Agent
Agente autónomo de seguridad con LLM.

Sprint 5 Session 1 - Tasks 09-16
Detecta anomalías, alertas de seguridad, y toma acciones correctivas.

Features:
- Análisis LLM de amenazas de seguridad
- Detección de anomalías en tiempo real
- Integración con AlertSystem central
- Bucle de monitoreo autónomo
- Persistencia SQLite de amenazas
- Gestión de ciclo de vida de amenazas

Usage:
    agent = create_security_agent()
    
    # Ejecutar un ciclo
    result = agent.run_cycle()
    
    # Iniciar monitoreo continuo
    agent.start_monitoring_loop(interval_seconds=60.0)
    
    # Detener monitoreo
    agent.stop_monitoring_loop()

LOW_RAM: Persistencia SQLite, lazy init de LLM, GC forzado.
"""

import sqlite3
import gc
import time
import logging
import hashlib
import json
from pathlib import Path
from typing import Dict, Any, Optional, List
from datetime import datetime

from IMV.core.agents.base_agent import BaseAgent, AgentStatus, AgentObservation, AgentAction
from IMV.core.llm_service import LLMService, LLMResponse
try:
    from IMV.core.alert_system import AlertSystem, get_alert_system, AlertSeverity
except ImportError:
    # Fallback si alert_system no tiene estas clases
    class AlertSystem:
        pass
    def get_alert_system():
        return AlertSystem()
    class AlertSeverity:
        INFO = "info"
        WARNING = "warning"
        CRITICAL = "critical"

class SecurityAgent(BaseAgent):
    """
    Agente de seguridad autónomo.
    
    Responsabilidades:
    - Monitorear logs de seguridad
    - Detectar anomalías usando LLM
    - Generar alertas de seguridad (integrado con AlertSystem)
    - Sugerir/toma acciones correctivas
    
    Sprint 5 Session 1 - Tasks 09-12: SecurityAgent + AlertSystem
    """
    
    agent_id: str = "security_agent"
    
    def __init__(self, db_dir: Optional[Path] = None):
        """Inicializar agente de seguridad."""
        super().__init__(db_dir)
        
        # Configuración específica de seguridad
        self.threat_level: str = "normal"  # normal, elevated, high, critical
        self.active_threats: List[Dict[str, Any]] = []
        self.last_scan: Optional[float] = None
        
        # Umbrales de detección
        self.thresholds = {
            "failed_login_attempts": 5,
            "suspicious_ips": 3,
            "anomaly_score": 0.7
        }
        
        # AlertSystem integration (S5-S1-12)
        self._alert_system: Optional[AlertSystem] = None
        
        # Inicializar tablas específicas
        self._init_security_tables()
        
        logging.info(f"[{self.agent_id}] Security Agent inicializado (con AlertSystem)")
        gc.collect()
    
    def _init_security_tables(self) -> None:
        """Inicializar tablas específicas de seguridad."""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        
        # Tabla de amenazas detectadas
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS security_threats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp REAL,
                threat_type TEXT,
                severity TEXT,
                source TEXT,
                details TEXT,
                llm_analysis TEXT,
                action_taken TEXT,
                resolved INTEGER DEFAULT 0
            )
        """)
        
        # Tabla de logs de seguridad
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS security_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp REAL,
                log_type TEXT,
                source_ip TEXT,
                user_agent TEXT,
                action TEXT,
                result TEXT,
                anomaly_score REAL
            )
        """)
        
        conn.commit()
        conn.close()
        gc.collect()
    
    def _gather_context(self) -> Dict[str, Any]:
        """Recolectar contexto de seguridad del sistema."""
        context = super()._gather_context()
        
        # Agregar datos específicos de seguridad
        try:
            # Simular lectura de logs de autenticación
            # En producción, esto leería de archivos reales
            context["security_data"] = {
                "failed_logins_last_hour": self._count_recent_events("failed_login", 3600),
                "suspicious_ips": self._get_suspicious_ips(),
                "system_alerts": self._get_system_alerts(),
                "last_scan": self.last_scan
            }
            
            # Métricas del sistema
            context["system_metrics"] = {
                "cpu_percent": self._get_cpu_usage(),
                "memory_percent": self._get_memory_usage(),
                "disk_usage": self._get_disk_usage()
            }
            
        except Exception as e:
            logging.error(f"[{self.agent_id}] Error recolectando contexto: {e}")
            context["security_data"] = {"error": str(e)}
        
        return context
    
    def _count_recent_events(self, event_type: str, seconds: int) -> int:
        """Contar eventos recientes en base de datos."""
        try:
            cutoff = time.time() - seconds
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            cursor.execute(
                """SELECT COUNT(*) FROM security_logs 
                   WHERE log_type = ? AND timestamp > ?""",
                (event_type, cutoff)
            )
            count = cursor.fetchone()[0]
            conn.close()
            return count
        except Exception:
            return 0
    
    def _get_suspicious_ips(self) -> List[str]:
        """Obtener lista de IPs sospechosas."""
        # En producción, analizar logs reales
        return []
    
    def _get_system_alerts(self) -> List[str]:
        """Obtener alertas del sistema."""
        return []
    
    def _get_cpu_usage(self) -> float:
        """Obtener uso de CPU."""
        try:
            import psutil
            return psutil.cpu_percent(interval=0.1)
        except:
            return 0.0
    
    def _get_memory_usage(self) -> float:
        """Obtener uso de memoria."""
        try:
            import psutil
            return psutil.virtual_memory().percent
        except:
            return 0.0
    
    def _get_disk_usage(self) -> float:
        """Obtener uso de disco."""
        try:
            import psutil
            return psutil.disk_usage('/').percent
        except:
            return 0.0
    
    def analyze(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analizar contexto de seguridad usando LLM.
        
        Args:
            context: Datos del sistema a analizar
            
        Returns:
            Análisis de seguridad con amenazas detectadas
        """
        try:
            llm = self._get_llm()
            
            # Construir prompt para análisis de seguridad
            security_data = context.get("security_data", {})
            system_metrics = context.get("system_metrics", {})
            
            prompt = f"""Analiza el siguiente contexto de seguridad del sistema:

Datos de Seguridad:
- Intentos fallidos última hora: {security_data.get('failed_logins_last_hour', 0)}
- IPs sospechosas detectadas: {len(security_data.get('suspicious_ips', []))}
- Alertas del sistema: {len(security_data.get('system_alerts', []))}

Métricas del Sistema:
- CPU: {system_metrics.get('cpu_percent', 0):.1f}%
- Memoria: {system_metrics.get('memory_percent', 0):.1f}%
- Disco: {system_metrics.get('disk_usage', 0):.1f}%

Identifica:
1. Amenazas potenciales (0-10, donde 10 es crítico)
2. Anomalías detectadas
3. Acciones recomendadas

Responde en formato JSON:
{{
    "threat_level": "normal|elevated|high|critical",
    "threat_score": 0.0-10.0,
    "anomalies": ["descripción 1", "descripción 2"],
    "recommendations": ["acción 1", "acción 2"],
    "immediate_action_required": true|false
}}"""
            
            # Llamar a LLM
            response = llm.generate(prompt, use_cache=True)
            
            if response.success:
                # Parsear respuesta JSON
                try:
                    analysis = json.loads(response.content)
                    analysis["llm_provider"] = response.provider.value
                    analysis["llm_model"] = response.model_used
                    analysis["latency_ms"] = response.latency_ms
                    return analysis
                except json.JSONDecodeError:
                    # Si no es JSON válido, crear análisis básico
                    return {
                        "threat_level": "normal",
                        "threat_score": 0.0,
                        "anomalies": [],
                        "recommendations": ["Revisar logs manualmente"],
                        "immediate_action_required": False,
                        "llm_response": response.content[:200],
                        "error": "JSON parse failed"
                    }
            else:
                return {
                    "threat_level": "unknown",
                    "threat_score": 0.0,
                    "anomalies": [],
                    "recommendations": ["Verificar conexión LLM"],
                    "immediate_action_required": False,
                    "error": response.error
                }
                
        except Exception as e:
            logging.error(f"[{self.agent_id}] Error en análisis LLM: {e}")
            return {
                "threat_level": "unknown",
                "threat_score": 0.0,
                "anomalies": [],
                "recommendations": [f"Error: {str(e)}"],
                "immediate_action_required": False,
                "error": str(e)
            }
    
    def act(self, analysis: Dict[str, Any]) -> AgentAction:
        """
        Ejecutar acciones basadas en análisis de seguridad.
        
        Args:
            analysis: Resultado del análisis de seguridad
            
        Returns:
            Acción ejecutada
        """
        threat_level = analysis.get("threat_level", "normal")
        threat_score = analysis.get("threat_score", 0.0)
        immediate_action = analysis.get("immediate_action_required", False)
        recommendations = analysis.get("recommendations", [])
        
        action_taken = "monitor"
        action_params = {}
        
        # Determinar acción basada en nivel de amenaza
        if immediate_action or threat_score >= 8.0:
            # Amenaza crítica
            action_taken = "critical_alert"
            action_params = {
                "alert_channels": ["email", "dashboard", "log"],
                "escalate": True,
                "block_suspicious_ips": True
            }
            self._create_security_alert("critical", analysis)
            
        elif threat_level == "high" or threat_score >= 6.0:
            # Amenaza alta
            action_taken = "high_alert"
            action_params = {
                "alert_channels": ["dashboard", "log"],
                "increase_monitoring": True
            }
            self._create_security_alert("high", analysis)
            
        elif threat_level == "elevated" or threat_score >= 4.0:
            # Amenaza elevada
            action_taken = "elevated_monitoring"
            action_params = {
                "alert_channels": ["log"],
                "log_detailed": True
            }
            
        else:
            # Normal - monitoreo estándar
            action_taken = "standard_monitoring"
            action_params = {"log_summary": True}
        
        # Actualizar estado interno
        self.threat_level = threat_level
        if threat_level in ["high", "critical"]:
            self.active_threats.append({
                "timestamp": time.time(),
                "level": threat_level,
                "score": threat_score,
                "recommendations": recommendations
            })
        
        # Crear acción
        action = AgentAction(
            action_type=action_taken,
            target="security_system",
            parameters=action_params,
            timestamp=time.time(),
            llm_reasoning=str(recommendations),
            confidence=min(threat_score / 10.0, 1.0),
            executed=True,
            result={
                "threat_level": threat_level,
                "threat_score": threat_score,
                "actions_triggered": len(action_params)
            }
        )
        
        return action
    
    def _get_alert_system(self) -> AlertSystem:
        """Obtener AlertSystem (lazy initialization)."""
        if self._alert_system is None:
            self._alert_system = get_alert_system()
        return self._alert_system
    
    def _create_security_alert(self, severity: str, analysis: Dict[str, Any]) -> None:
        """Crear alerta de seguridad en DB y AlertSystem."""
        try:
            # 1. Persistir en SQLite del agente
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            cursor.execute(
                """INSERT INTO security_threats 
                   (timestamp, threat_type, severity, source, details, llm_analysis, action_taken)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (time.time(),
                 "llm_analysis",
                 severity,
                 "security_agent",
                 json.dumps(analysis.get("anomalies", [])),
                 json.dumps(analysis),
                 "alert_created")
            )
            conn.commit()
            conn.close()
            
            # 2. Enviar a AlertSystem central (S5-S1-12)
            try:
                alert_system = self._get_alert_system()
                alert_severity = AlertSeverity.CRITICAL if severity == "critical" else \
                               AlertSeverity.ERROR if severity == "high" else \
                               AlertSeverity.WARNING if severity == "elevated" else \
                               AlertSeverity.INFO
                
                alert_system.create_alert(
                    severity=alert_severity,
                    source=f"security_agent.{self.agent_id}",
                    message=f"Security threat detected: {severity}",
                    details=analysis,
                    auto_escalate=(severity == "critical")
                )
            except Exception as e:
                logging.warning(f"[{self.agent_id}] No se pudo enviar alerta a AlertSystem: {e}")
            
            gc.collect()
            logging.warning(f"[{self.agent_id}] Alerta de seguridad creada: {severity}")
            
        except Exception as e:
            logging.error(f"[{self.agent_id}] Error creando alerta: {e}")
    
    def get_active_threats(self, since_seconds: int = 3600) -> List[Dict[str, Any]]:
        """Obtener amenazas activas recientes."""
        try:
            cutoff = time.time() - since_seconds
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            cursor.execute(
                """SELECT timestamp, threat_type, severity, details, action_taken, resolved
                   FROM security_threats 
                   WHERE timestamp > ? AND resolved = 0
                   ORDER BY timestamp DESC""",
                (cutoff,)
            )
            rows = cursor.fetchall()
            conn.close()
            
            return [
                {
                    "timestamp": row[0],
                    "type": row[1],
                    "severity": row[2],
                    "details": row[3],
                    "action": row[4],
                    "resolved": bool(row[5])
                }
                for row in rows
            ]
            
        except Exception as e:
            logging.error(f"[{self.agent_id}] Error obteniendo amenazas: {e}")
            return []
    
    def resolve_threat(self, threat_id: int) -> bool:
        """Marcar amenaza como resuelta."""
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE security_threats SET resolved = 1 WHERE id = ?",
                (threat_id,)
            )
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            logging.error(f"[{self.agent_id}] Error resolviendo amenaza: {e}")
            return False
    
    # ========== Task S5-S1-14: Bucle de monitoreo autónomo ==========
    
    def start_monitoring_loop(
        self,
        interval_seconds: float = 60.0,
        max_iterations: Optional[int] = None,
        callback: Optional[callable] = None
    ) -> None:
        """
        Iniciar bucle de monitoreo autónomo.
        
        Sprint 5 Session 1 - Task S5-S1-14
        Ejecuta run_cycle() periódicamente hasta que se detenga.
        
        Args:
            interval_seconds: Intervalo entre ciclos (default: 60s)
            max_iterations: Máximo número de iteraciones (None = infinito)
            callback: Función opcional a llamar después de cada ciclo
                     recibe el resultado del ciclo como parámetro
        """
        import threading
        
        self._stop_event = threading.Event()
        self._monitoring_thread: Optional[threading.Thread] = None
        self._iteration_count = 0
        
        def _monitoring_worker():
            """Worker thread para el bucle de monitoreo."""
            logging.info(f"[{self.agent_id}] Bucle de monitoreo iniciado (intervalo: {interval_seconds}s)")
            
            while not self._stop_event.is_set():
                try:
                    # Ejecutar ciclo
                    result = self.run_cycle()
                    self._iteration_count += 1
                    
                    # Llamar callback si existe
                    if callback and callable(callback):
                        try:
                            callback(result)
                        except Exception as e:
                            logging.error(f"[{self.agent_id}] Error en callback: {e}")
                    
                    # Log resultado
                    if result.get("success"):
                        analysis = result.get("analysis", {})
                        threat_level = analysis.get("threat_level", "normal")
                        if threat_level in ["high", "critical"]:
                            logging.warning(
                                f"[{self.agent_id}] Ciclo {self._iteration_count}: "
                                f"Amenaza {threat_level.upper()} detectada"
                            )
                    else:
                        logging.error(
                            f"[{self.agent_id}] Ciclo {self._iteration_count} falló: "
                            f"{result.get('error', 'Unknown error')}"
                        )
                    
                    # Verificar max_iterations
                    if max_iterations and self._iteration_count >= max_iterations:
                        logging.info(
                            f"[{self.agent_id}] Máximo de iteraciones ({max_iterations}) alcanzado. "
                            f"Deteniendo bucle."
                        )
                        break
                    
                    # Esperar intervalo (con chequeo de stop_event)
                    self._stop_event.wait(timeout=interval_seconds)
                    
                except Exception as e:
                    logging.error(f"[{self.agent_id}] Error en bucle de monitoreo: {e}")
                    self._stop_event.wait(timeout=interval_seconds)  # Esperar antes de reintentar
            
            logging.info(f"[{self.agent_id}] Bucle de monitoreo detenido. "
                        f"Total ciclos: {self._iteration_count}")
        
        # Iniciar thread
        self._monitoring_thread = threading.Thread(
            target=_monitoring_worker,
            name=f"{self.agent_id}_monitor",
            daemon=True
        )
        self._monitoring_thread.start()
    
    def stop_monitoring_loop(self) -> None:
        """
        Detener bucle de monitoreo.
        
        Señaliza al thread para que se detenga de forma segura.
        """
        if hasattr(self, '_stop_event') and self._stop_event:
            logging.info(f"[{self.agent_id}] Solicitando detención del bucle de monitoreo...")
            self._stop_event.set()
            
            # Esperar a que el thread termine (con timeout)
            if self._monitoring_thread and self._monitoring_thread.is_alive():
                self._monitoring_thread.join(timeout=5.0)
                if self._monitoring_thread.is_alive():
                    logging.warning(f"[{self.agent_id}] El thread de monitoreo no respondió a la señal de stop")
        else:
            logging.warning(f"[{self.agent_id}] No hay bucle de monitoreo activo para detener")
    
    def is_monitoring_active(self) -> bool:
        """
        Verificar si el bucle de monitoreo está activo.
        
        Returns:
            True si el bucle está corriendo
        """
        if hasattr(self, '_monitoring_thread') and self._monitoring_thread:
            return self._monitoring_thread.is_alive()
        return False
    
    def get_monitoring_stats(self) -> Dict[str, Any]:
        """
        Obtener estadísticas del monitoreo.
        
        Returns:
            Diccionario con estadísticas
        """
        return {
            "is_active": self.is_monitoring_active(),
            "iteration_count": getattr(self, '_iteration_count', 0),
            "agent_status": self.status.value,
            "active_threats": len(self.active_threats),
            "threat_level": self.threat_level
        }


def create_security_agent(db_dir: Optional[Path] = None) -> SecurityAgent:
    """Factory function para crear SecurityAgent."""
    return SecurityAgent(db_dir)


# Validación
if __name__ == "__main__":
    print("🔒 Security Agent - SUITE SOBERANA")
    print("=" * 50)
    
    agent = create_security_agent()
    
    print(f"\nEstado del agente:")
    status = agent.get_status()
    for key, value in status.items():
        print(f"  {key}: {value}")
    
    print("\n✅ Security Agent listo")
    print("\nUso:")
    print("  from IMV.core.agents.security_agent import create_security_agent")
    print("  agent = create_security_agent()")
    print("  result = agent.run_cycle()")
