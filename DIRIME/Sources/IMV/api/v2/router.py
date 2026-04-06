"""
API v2 Router - Sprint 5 Session 4

Task S5-S4-02: Crear API v2 - módulo base con versioning
"""

from flask import Blueprint

v2_bp = Blueprint("api_v2", __name__, url_prefix="/api/v2")


@v2_bp.get("/health")
def health_v2():
    """V2: health check extendido con cognitive state."""
    from IMV.core.health import verify_all_systems
    from IMV.core.cognitive_state import CognitiveState
    
    h = verify_all_systems()
    cs = CognitiveState().current_state()
    
    return {
        "health": h,
        "cognitive": cs,
        "api_version": "2.0",
        "timestamp": h.get("timestamp")
    }
