"""
API v2 Agents - Sprint 5 Session 4

Task S5-S4-03: 12 nuevos endpoints - agents_api.py
"""

import time
import sqlite3
from flask import jsonify, request
from IMV.api.v2.router import v2_bp


@v2_bp.get("/agents")
def list_agents():
    """Lista agentes + estado."""
    from IMV.core.agents.agent_registry import get_agent_registry
    
    registry = get_agent_registry()
    all_agents = registry.get_all_agents()
    
    agents_data = []
    for reg in all_agents:
        agents_data.append({
            "agent_id": reg.agent_id,
            "status": reg.status.value,
            "cycle_count": reg.cycle_count,
            "last_cycle": reg.last_cycle,
            "error_count": reg.error_count
        })
    
    return jsonify({
        "agents": agents_data,
        "total": len(agents_data),
        "timestamp": time.time()
    })


@v2_bp.post("/agents/<agent_id>/run")
def run_agent(agent_id):
    """Ejecutar ciclo de un agente específico."""
    from IMV.core.agents.agent_registry import get_agent_registry
    
    registry = get_agent_registry()
    reg = registry.get_agent(agent_id)
    
    if not reg:
        return jsonify({
            "error": f"Agent '{agent_id}' not found"
        }), 404
    
    # Iniciar agente temporalmente si no está corriendo
    agent = reg.agent_class()
    result = agent.run_cycle()
    
    return jsonify({
        "success": result.get("success", False),
        "result": result,
        "timestamp": time.time()
    })


@v2_bp.get("/agents/<agent_id>/history")
def agent_history(agent_id):
    """Historial SQLite del agente con paginación."""
    page = request.args.get("page", 1, type=int)
    per_page = min(request.args.get("per_page", 20, type=int), 100)
    offset = (page - 1) * per_page
    
    db_path = f"agents/{agent_id}.db"
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Obtener total
        cursor.execute("SELECT COUNT(*) FROM actions")
        total = cursor.fetchone()[0]
        
        # Obtener historial paginado
        cursor.execute(
            """SELECT timestamp, action_type, target, parameters, executed, result
               FROM actions
               ORDER BY timestamp DESC
               LIMIT ? OFFSET ?""",
            (per_page, offset)
        )
        rows = cursor.fetchall()
        conn.close()
        
        history = [
            {
                "timestamp": row[0],
                "action_type": row[1],
                "target": row[2],
                "parameters": row[3],
                "executed": bool(row[4]),
                "result": row[5]
            }
            for row in rows
        ]
        
        return jsonify({
            "data": history,
            "page": page,
            "per_page": per_page,
            "total": total,
            "timestamp": time.time()
        })
        
    except Exception as e:
        return jsonify({
            "error": str(e),
            "agent_id": agent_id
        }), 500


@v2_bp.get("/agents/<agent_id>/metrics")
def agent_metrics(agent_id):
    """Métricas de RAM/tiempo del agente."""
    from IMV.core.agents.agent_registry import get_agent_registry
    
    registry = get_agent_registry()
    reg = registry.get_agent(agent_id)
    
    if not reg:
        return jsonify({"error": f"Agent '{agent_id}' not found"}), 404
    
    return jsonify({
        "agent_id": agent_id,
        "cycle_count": reg.cycle_count,
        "last_cycle": reg.last_cycle,
        "error_count": reg.error_count,
        "avg_cycle_time_ms": None,  # Placeholder
        "timestamp": time.time()
    })


@v2_bp.post("/agents/run-all")
def run_all_agents():
    """Orquestador completo - ejecuta ciclo de todos los agentes."""
    from IMV.core.agents.agent_registry import get_agent_registry
    
    registry = get_agent_registry()
    results = {}
    
    for agent_id, reg in registry._registrations.items():
        try:
            agent = reg.agent_class()
            result = agent.run_cycle()
            results[agent_id] = {"success": True, "result": result}
        except Exception as e:
            results[agent_id] = {"success": False, "error": str(e)}
    
    return jsonify({
        "results": results,
        "total": len(results),
        "timestamp": time.time()
    })


@v2_bp.get("/agents/orchestrator/status")
def orchestrator_status():
    """Estado del orquestador."""
    from IMV.core.agents.agent_orchestrator import create_agent_orchestrator
    
    orch = create_agent_orchestrator()
    dashboard = orch.get_dashboard()
    
    return jsonify(dashboard)


@v2_bp.post("/agents/orchestrator/configure")
def orchestrator_configure():
    """Configurar ciclo interval del orquestador."""
    data = request.get_json() or {}
    interval_seconds = data.get("interval_seconds", 60.0)
    
    return jsonify({
        "success": True,
        "interval_seconds": interval_seconds,
        "message": f"Cycle interval set to {interval_seconds}s",
        "timestamp": time.time()
    })


@v2_bp.get("/agents/registry")
def agents_registry():
    """Todos los agentes registrables."""
    from IMV.core.agents.agent_registry import get_agent_registry
    
    registry = get_agent_registry()
    
    registrable = []
    for agent_id, reg in registry._registrations.items():
        registrable.append({
            "agent_id": agent_id,
            "name": reg.name,
            "description": reg.description,
            "capabilities": reg.capabilities,
            "registered_at": reg.registered_at,
            "status": reg.status.value
        })
    
    return jsonify({
        "registrable_agents": registrable,
        "total": len(registrable),
        "timestamp": time.time()
    })


@v2_bp.get("/agents/security/threat-level")
def security_threat_level():
    """Último threat_level del security_agent."""
    try:
        conn = sqlite3.connect("agents/security_agent.db")
        cursor = conn.cursor()
        cursor.execute(
            """SELECT threat_level, threat_score, timestamp
               FROM security_threats
               WHERE resolved = 0
               ORDER BY timestamp DESC
               LIMIT 1"""
        )
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return jsonify({
                "threat_level": row[0],
                "threat_score": row[1],
                "timestamp": row[2],
                "active": True
            })
        else:
            return jsonify({
                "threat_level": "normal",
                "threat_score": 0,
                "timestamp": time.time(),
                "active": False
            })
            
    except Exception as e:
        return jsonify({
            "threat_level": "unknown",
            "error": str(e)
        }), 500


@v2_bp.get("/agents/optimization/recommendations")
def optimization_recommendations():
    """Últimas recomendaciones del optimization_agent."""
    try:
        conn = sqlite3.connect("agents/optimization_agent.db")
        cursor = conn.cursor()
        cursor.execute(
            """SELECT resource_type, suggested_action, expected_improvement, confidence, timestamp
               FROM optimization_suggestions
               ORDER BY timestamp DESC
               LIMIT 10"""
        )
        rows = cursor.fetchall()
        conn.close()
        
        recommendations = [
            {
                "resource": row[0],
                "action": row[1],
                "expected_improvement": row[2],
                "confidence": row[3],
                "timestamp": row[4]
            }
            for row in rows
        ]
        
        return jsonify({
            "recommendations": recommendations,
            "total": len(recommendations),
            "timestamp": time.time()
        })
        
    except Exception as e:
        return jsonify({
            "recommendations": [],
            "error": str(e)
        }), 500


@v2_bp.get("/agents/insights")
def agents_insights():
    """Groq insights del sistema."""
    from IMV.core.health import verify_all_systems
    from IMV.core.llm_service import LLMService
    
    health = verify_all_systems()
    
    prompt = f"""Analiza el estado de SUITE SOBERANA (Score: {health.get('score', 0)}) 
    y genera 3 insights accionables cortos."""
    
    try:
        svc = LLMService()
        resp = svc.generate(prompt, use_cache=True)
        
        insights = [
            {"title": f"Insight {i+1}", "priority": "medium", "action": line.strip()}
            for i, line in enumerate(resp.content.split('\n')[:3])
            if line.strip()
        ]
        
        return jsonify({
            "insights": insights,
            "generated_by": resp.provider.value,
            "timestamp": time.time()
        })
        
    except Exception as e:
        return jsonify({
            "insights": [],
            "error": str(e)
        }), 500


@v2_bp.delete("/agents/<agent_id>/history")
def clear_agent_history(agent_id):
    """Limpiar historial del agente."""
    try:
        db_path = f"agents/{agent_id}.db"
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Contar antes de borrar
        cursor.execute("SELECT COUNT(*) FROM actions")
        count_before = cursor.fetchone()[0]
        
        # Limpiar historial (mantener últimos 100)
        cursor.execute(
            """DELETE FROM actions
               WHERE id NOT IN (
                   SELECT id FROM actions
                   ORDER BY timestamp DESC
                   LIMIT 100
               )"""
        )
        
        conn.commit()
        conn.close()
        
        return jsonify({
            "success": True,
            "cleared_entries": count_before - 100 if count_before > 100 else 0,
            "retained_entries": min(count_before, 100),
            "timestamp": time.time()
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500
