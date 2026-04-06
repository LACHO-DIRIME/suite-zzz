"""
NetworkAgent - Sprint 5 Session 5

Task S5-S5-01: Crear NetworkAgent - monitoreo de conectividad y APIs

Monitorea: conectividad a APIs LLM, latencia, rate limits.
"""

import os
import time
import sqlite3
import gc
from pathlib import Path
from typing import Dict, Any, Optional

from IMV.core.agents.base_agent import BaseAgent


class NetworkAgent(BaseAgent):
    """
    Agente de monitoreo de red y APIs LLM.
    
    Monitorea la conectividad a los providers LLM:
    - Groq API
    - OpenRouter
    - HuggingFace
    
    Detecta caídas de servicios y sugiere acciones de fallback.
    """
    
    agent_id = "network_agent"
    
    ENDPOINTS_TO_MONITOR = [
        ("groq", "https://api.groq.com/openai/v1/models"),
        ("openrouter", "https://openrouter.ai/api/v1/models"),
        ("huggingface", "https://api-inference.huggingface.co/"),
    ]
    
    def __init__(self, db_dir: Optional[Path] = None):
        """Inicializar NetworkAgent."""
        self.db_dir = db_dir if db_dir is not None else Path("data/agents")
        super().__init__(self.db_dir)
        # BaseAgent ya crea la base de datos, solo agregamos tablas específicas
        self._add_network_tables()
        self.cycle_count = 0
    def _add_network_tables(self) -> None:
        """Agregar tablas específicas de NetworkAgent a la base de datos existente."""
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        
        # Tabla de logs de conectividad
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS connectivity_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp REAL,
                provider TEXT,
                up BOOLEAN,
                latency_ms REAL,
                status_code INTEGER,
                error TEXT
            )
        """)
        
        # Tabla de eventos de red
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS network_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp REAL,
                event_type TEXT,
                provider TEXT,
                severity TEXT,
                description TEXT
            )
        """)
        
        conn.commit()
        conn.close()
    
    def _gather_context(self) -> Dict[str, Any]:
        """
        Recopilar contexto de conectividad de los providers LLM.
        
        Returns:
            Dict con estado de cada provider
        """
        results = {}
        timestamp = time.time()
        
        for name, url in self.ENDPOINTS_TO_MONITOR:
            try:
                import requests
                
                t0 = time.time()
                
                # Obtener API key del entorno
                api_key = os.environ.get(f"{name.upper()}_API_KEY", "")
                
                headers = {}
                if api_key:
                    headers["Authorization"] = f"Bearer {api_key}"
                
                # Realizar request con timeout
                r = requests.get(url, timeout=5, headers=headers)
                
                latency_ms = (time.time() - t0) * 1000
                
                results[name] = {
                    "up": r.status_code < 500,
                    "status_code": r.status_code,
                    "latency_ms": round(latency_ms, 2),
                    "timestamp": timestamp
                }
                
                # Log en SQLite
                self._log_connectivity(name, r.status_code < 500, latency_ms, r.status_code, "")
                
            except requests.exceptions.Timeout:
                results[name] = {
                    "up": False,
                    "status_code": None,
                    "latency_ms": None,
                    "error": "timeout",
                    "timestamp": timestamp
                }
                self._log_connectivity(name, False, None, None, "timeout")
                
            except Exception as e:
                results[name] = {
                    "up": False,
                    "status_code": None,
                    "latency_ms": None,
                    "error": str(e)[:100],
                    "timestamp": timestamp
                }
                self._log_connectivity(name, False, None, None, str(e)[:100])
        
        return results
    
    def _log_connectivity(self, provider: str, up: bool, 
                          latency_ms: Optional[float], 
                          status_code: Optional[int], 
                          error: str) -> None:
        """Log de conectividad en SQLite."""
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            
            cursor.execute(
                """INSERT INTO connectivity_logs 
                   (timestamp, provider, up, latency_ms, status_code, error)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (time.time(), provider, up, latency_ms, status_code, error)
            )
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            # Silenciar errores de logging
            pass
    
    def analyze(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analizar estado de conectividad y detectar issues.
        
        Args:
            context: Dict con estado de cada provider
            
        Returns:
            Análisis con acciones recomendadas
        """
        down_providers = [k for k, v in context.items() if not v.get("up")]
        
        # Providers lentos (> 2 segundos)
        slow_providers = [
            k for k, v in context.items() 
            if v.get("up") and v.get("latency_ms", 0) > 2000
        ]
        
        analysis = {
            "status": "all_up" if not down_providers else "degraded",
            "providers": context,
            "down_count": len(down_providers),
            "slow_count": len(slow_providers),
            "down_providers": down_providers,
            "slow_providers": slow_providers,
            "timestamp": time.time()
        }
        
        # Si hay providers caídos, consultar LLM para recomendaciones
        if down_providers:
            try:
                prompt = f"""Los siguientes LLM providers están caídos: {down_providers}. 
                
¿Qué acción tomar? Considera:
1. Usar provider alternativo disponible
2. Notificar al administrador
3. Activar modo degradado

Responde en JSON:
{{"action": "switch_to|alert|degraded", "target_provider": "string", "reason": "string"}}"""
                
                response = self.llm.generate(prompt, use_cache=True)
                
                # Parsear respuesta JSON
                import json
                try:
                    llm_analysis = json.loads(response.content)
                    analysis.update(llm_analysis)
                    analysis["llm_provider"] = response.provider.value
                except json.JSONDecodeError:
                    analysis["llm_suggestion"] = response.content[:200]
                    
            except Exception as e:
                analysis["llm_error"] = str(e)
                # Fallback a acción por defecto
                analysis["action"] = "alert"
                analysis["reason"] = "LLM analysis failed, manual intervention required"
        
        return analysis
    
    def act(self, analysis: Dict[str, Any]) -> Dict[str, Any]:
        """
        Ejecutar acciones basadas en el análisis.
        
        Args:
            analysis: Dict con análisis y acción recomendada
            
        Returns:
            Resultado de la acción ejecutada
        """
        action_type = analysis.get("action", "none")
        result = {
            "action_type": action_type,
            "executed": False,
            "timestamp": time.time(),
            "target": analysis.get("target_provider", "all"),
            "parameters": {}
        }
        
        if action_type == "switch_to":
            target_provider = analysis.get("target_provider")
            if target_provider:
                # Notificar al LLMService (implementación futura)
                result["message"] = f"Solicitado cambio a provider: {target_provider}"
                result["executed"] = True
                
                # Log de evento
                self._log_network_event(
                    "provider_switch", 
                    target_provider, 
                    "info",
                    f"Switching from failing providers to {target_provider}"
                )
        
        elif action_type == "alert":
            down_providers = analysis.get("down_providers", [])
            
            # Crear alerta
            self._log_network_event(
                "provider_down",
                ",".join(down_providers),
                "warning",
                f"Providers down: {down_providers}"
            )
            
            result["message"] = f"Alerta creada para: {down_providers}"
            result["executed"] = True
        
        elif action_type == "degraded":
            result["message"] = "Modo degradado activado"
            result["executed"] = True
            
            self._log_network_event(
                "degraded_mode",
                "all",
                "warning",
                "System entering degraded mode due to network issues"
            )
        
        # Forzar GC después de actuar
        gc.collect()
        self.cycle_count += 1
        result["cycle"] = self.cycle_count
        return result
    
    def _log_network_event(self, event_type: str, provider: str, 
                           severity: str, description: str) -> None:
        """Log de evento de red."""
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            
            cursor.execute(
                """INSERT INTO network_events 
                   (timestamp, event_type, provider, severity, description)
                   VALUES (?, ?, ?, ?, ?)""",
                (time.time(), event_type, provider, severity, description)
            )
            
            conn.commit()
            conn.close()
            
        except Exception:
            pass
    
    def get_latest_status(self) -> Dict[str, Any]:
        """Obtener último estado de conectividad."""
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            
            # Obtener último check de cada provider
            cursor.execute("""
                SELECT provider, up, latency_ms, timestamp
                FROM connectivity_logs
                ORDER BY timestamp DESC
            """)
            
            rows = cursor.fetchall()
            conn.close()
            
            # Agrupar por provider, tomar el más reciente
            latest = {}
            for row in rows:
                provider = row[0]
                if provider not in latest:
                    latest[provider] = {
                        "up": bool(row[1]),
                        "latency_ms": row[2],
                        "timestamp": row[3]
                    }
            
            return {
                "latest": latest,
                "total_checks": len(rows),
                "timestamp": time.time()
            }
            
        except Exception as e:
            return {
                "error": str(e),
                "timestamp": time.time()
            }


def create_network_agent(db_dir: Optional[Path] = None) -> NetworkAgent:
    """Factory para crear NetworkAgent."""
    return NetworkAgent(db_dir)
