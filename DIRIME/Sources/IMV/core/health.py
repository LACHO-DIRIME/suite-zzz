"""
Health Check Module - Sprint 5 Session 2

Task S5-S2-30: Actualizar health.py con dashboard status

Verifica el estado de todos los sistemas incluyendo dashboard.
"""

import time
import gc
from pathlib import Path
from typing import Dict, Any, List


class HealthComponent:
    """Representa un componente del sistema con su estado."""
    
    def __init__(self, name: str, status: str, score: int, details: Dict = None):
        self.name = name
        self.status = status  # "OK", "DEGRADED", "ERROR"
        self.score = score  # 0-100
        self.details = details or {}
        self.timestamp = time.time()
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "status": self.status,
            "score": self.score,
            "details": self.details,
            "timestamp": self.timestamp
        }


def check_dashboard_status() -> HealthComponent:
    """Verificar estado del dashboard web."""
    try:
        # Verificar que dashboard existe
        dashboard_path = Path(__file__).parent.parent / "dashboard" / "app.py"
        
        if not dashboard_path.exists():
            return HealthComponent(
                "dashboard",
                "ERROR",
                0,
                {"error": "Dashboard files not found"}
            )
        
        # Intentar importar dashboard
        from dashboard.app import app
        
        # Verificar rutas principales
        routes = [rule.rule for rule in app.url_map.iter_rules()]
        
        has_api = any('/api/' in r for r in routes)
        has_ui = any(r == '/' for r in routes)
        
        if not has_api or not has_ui:
            return HealthComponent(
                "dashboard",
                "DEGRADED",
                60,
                {"warning": "Missing routes", "has_api": has_api, "has_ui": has_ui}
            )
        
        # Contar endpoints API
        api_count = len([r for r in routes if '/api/' in r])
        
        return HealthComponent(
            "dashboard",
            "OK",
            95,
            {
                "routes_total": len(routes),
                "api_endpoints": api_count,
                "status": "operational"
            }
        )
        
    except Exception as e:
        return HealthComponent(
            "dashboard",
            "ERROR",
            0,
            {"error": str(e)}
        )


def check_agent_system() -> HealthComponent:
    """Verificar sistema de agentes."""
    try:
        from IMV.core.agents.agent_registry import get_agent_registry
        
        registry = get_agent_registry()
        all_agents = registry.get_all_agents()
        
        total = len(all_agents)
        active = len([a for a in all_agents if a.status.value in ["running", "idle"]])
        
        score = 100 if total > 0 else 50
        if active < total:
            score = 70
        
        return HealthComponent(
            "agent_system",
            "OK" if score > 70 else "DEGRADED",
            score,
            {
                "agents_total": total,
                "agents_active": active,
                "agents_registered": list(registry._registrations.keys())
            }
        )
        
    except Exception as e:
        return HealthComponent(
            "agent_system",
            "ERROR",
            0,
            {"error": str(e)}
        )


def check_llm_service() -> HealthComponent:
    """Verificar servicio LLM."""
    try:
        from IMV.core.llm_service import LLMService
        
        svc = LLMService()
        
        # Verificar providers disponibles
        providers = []
        if svc._groq_api_key:
            providers.append("groq")
        if svc._openrouter_api_key:
            providers.append("openrouter")
        if svc._deepseek_api_key:
            providers.append("deepseek")
        
        # Mock siempre disponible
        providers.append("mock")
        
        score = 100 if "groq" in providers else 70 if "openrouter" in providers else 50
        
        return HealthComponent(
            "llm_service",
            "OK" if len(providers) > 1 else "DEGRADED",
            score,
            {
                "providers_available": providers,
                "primary_provider": providers[0] if providers else "none"
            }
        )
        
    except Exception as e:
        return HealthComponent(
            "llm_service",
            "ERROR",
            0,
            {"error": str(e)}
        )


def check_database_connections() -> HealthComponent:
    """Verificar conexiones a bases de datos."""
    dbs_ok = 0
    dbs_total = 0
    details = {}
    
    # Verificar agentes DB
    try:
        import sqlite3
        
        agent_dbs = [
            "agents/security_agent.db",
            "agents/optimization_agent.db",
            "agents/registry.db",
            "agents/metrics.db"
        ]
        
        for db_path in agent_dbs:
            dbs_total += 1
            try:
                conn = sqlite3.connect(db_path)
                conn.execute("SELECT 1")
                conn.close()
                dbs_ok += 1
                details[db_path] = "OK"
            except Exception as e:
                details[db_path] = f"ERROR: {str(e)[:50]}"
        
    except Exception as e:
        details["sqlite_error"] = str(e)
    
    score = int((dbs_ok / max(dbs_total, 1)) * 100)
    
    return HealthComponent(
        "database",
        "OK" if score > 80 else "DEGRADED" if score > 50 else "ERROR",
        score,
        {
            "databases_total": dbs_total,
            "databases_ok": dbs_ok,
            "details": details
        }
    )


def check_system_resources() -> HealthComponent:
    """Verificar recursos del sistema."""
    try:
        import psutil
        
        # RAM
        mem = psutil.virtual_memory()
        ram_percent = mem.percent
        ram_available_gb = mem.available / (1024**3)
        
        # CPU
        cpu_percent = psutil.cpu_percent(interval=0.1)
        
        # Disk
        disk = psutil.disk_usage('/')
        disk_percent = disk.percent
        
        # Calcular score
        score = 100
        if ram_percent > 85:
            score -= 30
        elif ram_percent > 70:
            score -= 15
            
        if cpu_percent > 90:
            score -= 20
        elif cpu_percent > 70:
            score -= 10
            
        if disk_percent > 90:
            score -= 20
        elif disk_percent > 80:
            score -= 10
        
        # Status
        if score >= 80:
            status = "OK"
        elif score >= 60:
            status = "DEGRADED"
        else:
            status = "ERROR"
        
        return HealthComponent(
            "system_resources",
            status,
            max(0, score),
            {
                "ram_percent": ram_percent,
                "ram_available_gb": round(ram_available_gb, 2),
                "cpu_percent": cpu_percent,
                "disk_percent": disk_percent
            }
        )
        
    except ImportError:
        return HealthComponent(
            "system_resources",
            "DEGRADED",
            50,
            {"warning": "psutil not available"}
        )
    except Exception as e:
        return HealthComponent(
            "system_resources",
            "ERROR",
            0,
            {"error": str(e)}
        )


def verify_all_systems() -> Dict[str, Any]:
    """
    Verificar todos los sistemas y retornar health completo.
    
    Returns:
        Dict con estado global y de cada componente
    """
    gc.collect()
    
    # Verificar todos los componentes
    components = [
        check_dashboard_status(),
        check_agent_system(),
        check_llm_service(),
        check_database_connections(),
        check_system_resources()
    ]
    
    # Calcular score global
    scores = [c.score for c in components]
    global_score = int(sum(scores) / len(scores))
    
    # Determinar status global
    error_count = sum(1 for c in components if c.status == "ERROR")
    degraded_count = sum(1 for c in components if c.status == "DEGRADED")
    
    if error_count > 0:
        global_status = "ERROR"
    elif degraded_count > 0:
        global_status = "DEGRADED"
    else:
        global_status = "OK"
    
    gc.collect()
    
    return {
        "suite_version": "v6.0.0-alpha",
        "score": global_score,
        "status": global_status,
        "timestamp": time.time(),
        "components": [c.to_dict() for c in components],
        "summary": {
            "total_components": len(components),
            "ok": sum(1 for c in components if c.status == "OK"),
            "degraded": degraded_count,
            "error": error_count
        }
    }


if __name__ == "__main__":
    print("🏥 Health Check - SUITE SOBERANA")
    print("=" * 50)
    
    health = verify_all_systems()
    
    print(f"\nScore Global: {health['score']}/100")
    print(f"Status: {health['status']}")
    print(f"Componentes: {health['summary']['ok']} OK, {health['summary']['degraded']} DEGRADED, {health['summary']['error']} ERROR")
    print()
    
    for comp in health['components']:
        icon = "✅" if comp['status'] == "OK" else "⚠️" if comp['status'] == "DEGRADED" else "❌"
        print(f"{icon} {comp['name']}: {comp['status']} ({comp['score']}/100)")
    
    print("\n" + "=" * 50)
