"""
Supabase Configuration for 10197210DRM IMV System
GAP_8: Supabase + Cloudflare Integration
CLOUD_3: Supabase Database and Storage
"""

import os
from typing import Dict, Any

# Supabase Configuration
# TODO: Replace with actual values from README or environment
SUPABASE_CONFIG: Dict[str, str] = {
    "url": os.getenv("SUPABASE_URL", "https://placeholder.supabase.co"),
    "key": os.getenv("SUPABASE_KEY", "placeholder-anon-key"),
    "service_key": os.getenv("SUPABASE_SERVICE_KEY", "placeholder-service-key"),
}

# Database schema configuration
DATABASE_TABLES: Dict[str, Dict[str, Any]] = {
    "system_state": {
        "columns": {
            "id": "INTEGER PRIMARY KEY",
            "timestamp": "TEXT NOT NULL",
            "scalar": "REAL NOT NULL",
            "cristales": "INTEGER NOT NULL",
            "status": "TEXT NOT NULL"
        }
    },
    "activity_log": {
        "columns": {
            "id": "INTEGER PRIMARY KEY",
            "timestamp": "TEXT NOT NULL",
            "component": "TEXT NOT NULL",
            "action": "TEXT NOT NULL",
            "details": "TEXT"
        }
    },
    "grammar_contracts": {
        "columns": {
            "id": "INTEGER PRIMARY KEY",
            "name": "TEXT NOT NULL",
            "contract": "TEXT NOT NULL",
            "status": "TEXT NOT NULL",
            "created_at": "TEXT NOT NULL"
        }
    }
}

# Storage buckets configuration
STORAGE_BUCKETS: Dict[str, Dict[str, Any]] = {
    "corpus": {
        "public": False,
        "allowed_mime_types": ["text/plain", "text/markdown", "application/json"],
        "max_file_size": 50 * 1024 * 1024,  # 50MB
    },
    "exports": {
        "public": True,
        "allowed_mime_types": ["application/json", "text/csv"],
        "max_file_size": 10 * 1024 * 1024,  # 10MB
    }
}

def get_supabase_config() -> Dict[str, str]:
    """Get Supabase configuration"""
    return SUPABASE_CONFIG.copy()

def is_configured() -> bool:
    """Check if Supabase is properly configured"""
    url = SUPABASE_CONFIG["url"]
    key = SUPABASE_CONFIG["key"]
    return (
        url != "https://placeholder.supabase.co" and
        key != "placeholder-anon-key" and
        len(url) > 0 and
        len(key) > 0
    )
