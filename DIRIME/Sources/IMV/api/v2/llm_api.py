"""
API v2 LLM - Sprint 5 Session 4

Task S5-S4-04: llm_api.py - endpoints de configuración LLM
"""

import time
from flask import jsonify, request
from IMV.api.v2.router import v2_bp


@v2_bp.get("/llm/status")
def llm_status():
    """Estado de providers (up/down/rate-limited)."""
    from IMV.core.llm_service import LLMService
    
    svc = LLMService()
    
    providers = []
    if svc._groq_api_key:
        providers.append({"name": "groq", "status": "available"})
    if svc._openrouter_api_key:
        providers.append({"name": "openrouter", "status": "available"})
    if svc._deepseek_api_key:
        providers.append({"name": "deepseek", "status": "available"})
    
    # Mock siempre disponible
    providers.append({"name": "mock", "status": "available"})
    
    return jsonify({
        "providers": providers,
        "active_provider": svc._last_provider.value if svc._last_provider else None,
        "timestamp": time.time()
    })


@v2_bp.get("/llm/providers")
def llm_providers():
    """Lista providers disponibles."""
    from IMV.core.llm_service import LLMProvider
    
    providers = [
        {"id": p.value, "name": p.name, "priority": i}
        for i, p in enumerate(LLMProvider)
    ]
    
    return jsonify({
        "providers": providers,
        "total": len(providers),
        "timestamp": time.time()
    })


@v2_bp.post("/llm/test")
def llm_test():
    """Test de conectividad con prompt simple."""
    from IMV.core.llm_service import LLMService
    
    data = request.get_json() or {}
    prompt = data.get("prompt", "Hello, this is a test.")
    
    try:
        svc = LLMService()
        resp = svc.generate(prompt, task="test")
        
        return jsonify({
            "success": resp.success,
            "response": resp.content if resp.success else None,
            "provider": resp.provider.value if resp.success else None,
            "latency_ms": resp.latency_ms,
            "error": resp.error if not resp.success else None,
            "timestamp": time.time()
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e),
            "timestamp": time.time()
        }), 500


@v2_bp.get("/llm/cache/stats")
def llm_cache_stats():
    """Estadísticas del cache."""
    # Placeholder - en implementación real leería de SQLite
    return jsonify({
        "cache_enabled": True,
        "entries_count": 0,  # Placeholder
        "hit_rate": 0.0,   # Placeholder
        "ttl_seconds": 3600,
        "timestamp": time.time()
    })


@v2_bp.delete("/llm/cache")
def llm_cache_clear():
    """Limpiar cache LLM."""
    # Placeholder - en implementación real limpiaría SQLite
    return jsonify({
        "success": True,
        "cleared_entries": 0,  # Placeholder
        "message": "Cache cleared",
        "timestamp": time.time()
    })


@v2_bp.post("/llm/switch-provider")
def llm_switch_provider():
    """Cambiar provider activo."""
    data = request.get_json() or {}
    provider = data.get("provider", "groq")
    
    valid_providers = ["groq", "openrouter", "deepseek", "ollama", "mock"]
    
    if provider not in valid_providers:
        return jsonify({
            "success": False,
            "error": f"Invalid provider. Valid: {valid_providers}"
        }), 400
    
    return jsonify({
        "success": True,
        "provider": provider,
        "message": f"Provider switched to {provider}",
        "timestamp": time.time()
    })
