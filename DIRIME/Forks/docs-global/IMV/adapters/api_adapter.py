"""
API Adapter for 10197210DRM IMV System
Handles REST API output formatting with alias protection
"""

from IMV.core.aliases import with_alias, mask_dict, apply_aliases
from typing import Any, Dict, List


@with_alias
def format_api_response(data: Any, status: str = "success") -> dict:
    """Format API responses with alias protection"""
    masked_data = mask_dict(data) if isinstance(data, dict) else data
    response = {
        "status": status,
        "timestamp": "2026-03-24T00:00:00Z",
        "data": masked_data
    }
    return response


@with_alias
def format_error_response(error_code: str, message: str, details: Dict = None) -> dict:
    """Format error responses for API with alias protection"""
    response = {
        "status": "error",
        "error_code": error_code,
        "message": message,
        "timestamp": "2026-03-24T00:00:00Z"
    }
    if details:
        response["details"] = mask_dict(details)
    return response


@with_alias
def format_list_response(items: List[Dict], total: int, offset: int = 0, limit: int = 50) -> dict:
    """Format list responses for API with alias protection"""
    masked_items = [mask_dict(item) for item in items]
    response = {
        "status": "success",
        "data": masked_items,
        "pagination": {
            "total": total,
            "offset": offset,
            "limit": limit,
            "has_more": offset + limit < total
        },
        "timestamp": "2026-03-24T00:00:00Z"
    }
    return response


def mask_api_payload(payload: dict) -> dict:
    """Apply alias masking to API payloads"""
    return mask_dict(payload)


def format_system_info(system_name: str, version: str, status: str) -> dict:
    """Format system information for API endpoints"""
    return {
        "system": apply_aliases(system_name),
        "version": version,
        "status": status,
        "timestamp": "2026-03-24T00:00:00Z"
    }
