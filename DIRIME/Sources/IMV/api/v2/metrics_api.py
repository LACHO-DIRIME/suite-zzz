"""
API v2 Metrics - Sprint 5 Session 4

Task S5-S4-05: metrics_api.py - endpoints de métricas avanzadas
"""

import time
import gc
import sqlite3
from pathlib import Path
from flask import jsonify
from IMV.api.v2.router import v2_bp


@v2_bp.get("/metrics/memory")
def metrics_memory():
    """Perfil de memoria actual."""
    try:
        import psutil
        
        mem = psutil.virtual_memory()
        process = psutil.Process()
        
        return jsonify({
            "system": {
                "total_mb": mem.total / (1024 * 1024),
                "available_mb": mem.available / (1024 * 1024),
                "used_mb": mem.used / (1024 * 1024),
                "percent": mem.percent
            },
            "process": {
                "rss_mb": process.memory_info().rss / (1024 * 1024),
                "vms_mb": process.memory_info().vms / (1024 * 1024)
            },
            "timestamp": time.time()
        })
        
    except ImportError:
        return jsonify({
            "error": "psutil not available",
            "timestamp": time.time()
        }), 500


@v2_bp.get("/metrics/history")
def metrics_history():
    """Historial realtime_monitor."""
    try:
        from IMV.core.realtime_monitor import get_monitor
        
        monitor = get_monitor()
        snapshot = monitor.get_latest_snapshot()
        
        if snapshot:
            return jsonify({
                "snapshot": {
                    "timestamp": snapshot.timestamp,
                    "foundation_score": snapshot.foundation_score,
                    "memory_usage_mb": snapshot.memory_usage_mb,
                    "agents_loaded": snapshot.agents_loaded,
                    "agents_active_sessions": snapshot.agents_active_sessions,
                    "api_requests_total": snapshot.api_requests_total,
                    "api_errors_total": snapshot.api_errors_total
                },
                "timestamp": time.time()
            })
        else:
            return jsonify({
                "snapshot": None,
                "timestamp": time.time()
            })
            
    except Exception as e:
        return jsonify({
            "error": str(e),
            "timestamp": time.time()
        }), 500


@v2_bp.get("/metrics/db-sizes")
def metrics_db_sizes():
    """Tamaños de todas las DBs."""
    db_files = [
        "agents/security_agent.db",
        "agents/optimization_agent.db", 
        "agents/registry.db",
        "agents/metrics.db",
        "agents/orchestrator.db",
        "data/last_dinner.db"
    ]
    
    sizes = {}
    total_size = 0
    
    for db_file in db_files:
        path = Path(db_file)
        if path.exists():
            size_bytes = path.stat().st_size
            sizes[db_file] = {
                "bytes": size_bytes,
                "kb": round(size_bytes / 1024, 2)
            }
            total_size += size_bytes
    
    return jsonify({
        "databases": sizes,
        "total_bytes": total_size,
        "total_kb": round(total_size / 1024, 2),
        "timestamp": time.time()
    })


@v2_bp.get("/metrics/gc-stats")
def metrics_gc_stats():
    """Estadísticas GC."""
    gc_stats = gc.get_stats()
    
    return jsonify({
        "gc_generations": len(gc_stats),
        "gc_counts": gc.get_count(),
        "gc_thresholds": gc.get_threshold(),
        "gc_stats_detail": gc_stats,
        "timestamp": time.time()
    })


@v2_bp.post("/metrics/gc-collect")
def metrics_gc_collect():
    """Forzar GC con estadísticas."""
    # Medir antes
    gc_counts_before = gc.get_count()
    
    # Forzar GC
    gc.collect()
    
    # Medir después
    gc_counts_after = gc.get_count()
    
    # Memory info si psutil disponible
    memory_info = {}
    try:
        import psutil
        process = psutil.Process()
        memory_info = {
            "rss_mb": process.memory_info().rss / (1024 * 1024),
            "rss_after_gc": process.memory_info().rss / (1024 * 1024)
        }
    except:
        pass
    
    return jsonify({
        "success": True,
        "gc_counts_before": gc_counts_before,
        "gc_counts_after": gc_counts_after,
        "memory": memory_info,
        "timestamp": time.time()
    })


@v2_bp.get("/metrics/sql/analyze")
def metrics_sql_analyze():
    """Análisis de queries lentas (placeholder)."""
    return jsonify({
        "slow_queries": [],
        "total_queries": 0,
        "avg_query_time_ms": 0,
        "note": "Query analysis not implemented in this version",
        "timestamp": time.time()
    })
