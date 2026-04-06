"""
Request Validator - Sprint 5 Session 4

Task S5-S4-09: Validación de requests
"""

from functools import wraps
from flask import request, jsonify


def require_json(f):
    """
    Decorador para requerir Content-Type application/json en POST/PUT.
    
    Usage:
        @require_json
        def my_endpoint():
            ...
    """
    @wraps(f)
    def wrapper(*args, **kwargs):
        if request.method in ("POST", "PUT") and not request.is_json:
            return jsonify({
                "error": "Content-Type debe ser application/json"
            }), 415
        return f(*args, **kwargs)
    return wrapper


def validate_agent_id(f):
    """
    Decorador para validar agent_id en rutas.
    
    Usage:
        @validate_agent_id
        def agent_endpoint(agent_id=None):
            ...
    """
    @wraps(f)
    def wrapper(*args, agent_id=None, **kwargs):
        VALID_AGENTS = {
            "security_agent",
            "optimization_agent",
            "network_agent",
            "seat_health_agent"
        }
        
        if agent_id not in VALID_AGENTS:
            return jsonify({
                "error": f"Agente '{agent_id}' no válido",
                "valid": list(VALID_AGENTS)
            }), 404
        
        return f(*args, agent_id=agent_id, **kwargs)
    return wrapper


def require_api_key(f):
    """
    Decorador para requerir API key en header.
    
    Usage:
        @require_api_key
        def protected_endpoint():
            ...
    """
    @wraps(f)
    def wrapper(*args, **kwargs):
        api_key = request.headers.get('X-API-Key')
        
        if not api_key:
            return jsonify({
                "error": "API key requerida en header X-API-Key"
            }), 401
        
        # En implementación real, validar contra DB o env var
        valid_keys = ["test-key"]  # Placeholder
        
        if api_key not in valid_keys:
            return jsonify({
                "error": "API key inválida"
            }), 403
        
        return f(*args, **kwargs)
    return wrapper
