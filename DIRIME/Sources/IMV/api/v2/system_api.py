"""
API v2 System Info - Sprint 5 Session 4

Task S5-S4-24: Endpoint /api/v2/system/info
"""

import platform
import sys
from flask import jsonify
from IMV.api.v2.router import v2_bp


@v2_bp.get("/system/info")
def system_info():
    """Información del sistema."""
    return jsonify({
        "suite_version": "6.0.0",
        "python_version": sys.version,
        "platform": platform.platform(),
        "api_version": "2.0",
        "endpoints_count": 42,
        "llm_providers": ["groq", "openrouter", "huggingface"],
        "sprint": 5
    })
