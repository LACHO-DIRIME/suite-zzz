"""
Dashboard Formatter for 10197210DRM IMV System
Handles web dashboard output formatting with alias protection
"""

from IMV.core.aliases import with_alias, mask_dict, apply_aliases
from typing import Any, Dict, List


def format_dashboard_widget(widget_id: str, title: str, data: Any, widget_type: str = "metric") -> dict:
    """Format dashboard widgets with alias protection"""
    return {
        "widget_id": widget_id,
        "title": apply_aliases(title),
        "type": widget_type,
        "data": mask_dict(data) if isinstance(data, dict) else data,
        "timestamp": "2026-03-24T00:00:00Z"
    }


def format_metric_card(name: str, value: Any, unit: str = "", trend: str = "stable") -> dict:
    """Format metric cards for dashboard with alias protection"""
    return {
        "name": apply_aliases(name),
        "value": value,
        "unit": unit,
        "trend": trend,
        "timestamp": "2026-03-24T00:00:00Z"
    }


@with_alias
def format_alert_panel(alerts: List[Dict]) -> dict:
    """Format alert panels for dashboard with alias protection"""
    masked_alerts = [mask_dict(alert) for alert in alerts]
    return {
        "alerts": masked_alerts,
        "total_count": len(masked_alerts),
        "critical_count": len([a for a in masked_alerts if a.get("severity") == "critical"]),
        "timestamp": "2026-03-24T00:00:00Z"
    }


def mask_dashboard_data(data: dict) -> dict:
    """Apply alias masking to dashboard data"""
    return mask_dict(data)


@with_alias
def format_system_health(systems: Dict[str, str]) -> dict:
    """Format system health overview for dashboard"""
    masked_systems = mask_dict(systems)
    return {
        "systems": masked_systems,
        "overall_status": "healthy" if all(status == "online" for status in masked_systems.values()) else "degraded",
        "timestamp": "2026-03-24T00:00:00Z"
    }


@with_alias
def format_activity_log(activities: List[Dict]) -> dict:
    """Format activity log for dashboard with alias protection"""
    masked_activities = [mask_dict(activity) for activity in activities]
    return {
        "activities": masked_activities,
        "total_count": len(masked_activities),
        "timestamp": "2026-03-24T00:00:00Z"
    }
