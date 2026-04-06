"""
CLI Adapter for 10197210DRM IMV System
Handles command-line interface output formatting with alias protection
"""

from IMV.core.aliases import with_alias, mask_dict


@with_alias
def format_status_message(system: str, status: str, details: str = "") -> str:
    """Format status messages for CLI output with alias protection"""
    base = f"[{system}] {status}"
    if details:
        base += f" - {details}"
    return base


@with_alias
def format_error_message(error_code: str, message: str, context: str = "") -> str:
    """Format error messages for CLI output with alias protection"""
    base = f"ERROR {error_code}: {message}"
    if context:
        base += f" (Context: {context})"
    return base


@with_alias
def format_result_summary(operation: str, count: int, success: bool = True) -> str:
    """Format operation summary for CLI output with alias protection"""
    status = "SUCCESS" if success else "FAILED"
    return f"{operation}: {status} - {count} items processed"


def format_dict_output(data: dict) -> dict:
    """Format dictionary output for CLI with alias protection"""
    return mask_dict(data)


@with_alias
def format_log_entry(level: str, component: str, message: str) -> str:
    """Format log entries for CLI output with alias protection"""
    timestamp = "2026-03-24T00:00:00Z"  # Placeholder timestamp
    return f"{timestamp} [{level}] {component}: {message}"
