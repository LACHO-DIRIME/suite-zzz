"""
Rate Limiting para Dashboard - Sprint 5 Session 2

Task S5-S2-24: Implementar rate limiting básico en dashboard

Decorador para prevenir abuso de endpoints.
"""

import time
from functools import wraps
from flask import jsonify, request

# Almacenamiento simple de últimas llamadas por endpoint
_last_calls = {}

def rate_limit(calls_per_minute: int = 60):
    """
    Decorador para rate limiting en endpoints Flask.
    
    Args:
        calls_per_minute: Máximo número de llamadas permitidas por minuto
        
    Usage:
        @app.route("/api/insights")
        @rate_limit(calls_per_minute=10)  # 10 llamadas/minuto
        def insights():
            ...
    """
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            # Usar nombre de función como key
            key = f.__name__
            now = time.time()
            
            # Calcular tiempo mínimo entre llamadas
            min_interval = 60.0 / calls_per_minute
            
            # Verificar si hay llamada previa
            if key in _last_calls:
                last_call = _last_calls[key]
                elapsed = now - last_call
                
                if elapsed < min_interval:
                    # Rate limit exceeded
                    wait_time = min_interval - elapsed
                    return jsonify({
                        "error": "Rate limit exceeded",
                        "message": f"Too many requests. Please wait {wait_time:.1f} seconds.",
                        "retry_after": wait_time,
                        "calls_per_minute": calls_per_minute,
                        "timestamp": now
                    }), 429
            
            # Registrar esta llamada
            _last_calls[key] = now
            
            # Ejecutar función
            return f(*args, **kwargs)
        
        return wrapper
    return decorator


def rate_limit_by_ip(calls_per_minute: int = 60):
    """
    Rate limiting por IP del cliente (más granular).
    
    Args:
        calls_per_minute: Máximo número de llamadas permitidas por minuto por IP
    """
    _ip_calls = {}
    
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            # Obtener IP del cliente
            ip = request.environ.get('HTTP_X_FORWARDED_FOR', 
                   request.environ.get('REMOTE_ADDR', 'unknown'))
            
            key = f"{f.__name__}:{ip}"
            now = time.time()
            min_interval = 60.0 / calls_per_minute
            
            if key in _ip_calls:
                last_call = _ip_calls[key]
                elapsed = now - last_call
                
                if elapsed < min_interval:
                    wait_time = min_interval - elapsed
                    return jsonify({
                        "error": "Rate limit exceeded",
                        "message": f"Too many requests from {ip}. Please wait {wait_time:.1f} seconds.",
                        "retry_after": wait_time,
                        "calls_per_minute": calls_per_minute,
                        "timestamp": now
                    }), 429
            
            _ip_calls[key] = now
            return f(*args, **kwargs)
        
        return wrapper
    return decorator


def get_rate_limit_status():
    """Obtener estado actual de rate limiting."""
    now = time.time()
    status = {}
    
    for key, last_call in _last_calls.items():
        elapsed = now - last_call
        status[key] = {
            "last_call": last_call,
            "seconds_ago": elapsed,
            "available": True
        }
    
    return status


# Cleanup periódico de entradas antiguas (más de 1 hora)
def cleanup_old_entries(max_age_seconds: float = 3600):
    """Limpiar entradas de rate limiting antiguas."""
    now = time.time()
    keys_to_remove = [
        key for key, timestamp in _last_calls.items()
        if now - timestamp > max_age_seconds
    ]
    
    for key in keys_to_remove:
        del _last_calls[key]
    
    return len(keys_to_remove)


if __name__ == "__main__":
    print("🚦 Rate Limiting Module - SUITE SOBERANA")
    print("=" * 50)
    print("\nFunciones disponibles:")
    print("  - rate_limit(calls_per_minute)")
    print("  - rate_limit_by_ip(calls_per_minute)")
    print("  - get_rate_limit_status()")
    print("  - cleanup_old_entries(max_age_seconds)")
    print("\nUso típico:")
    print('  @rate_limit(calls_per_minute=10)')
    print('  def mi_endpoint():')
    print('      ...')
