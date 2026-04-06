"""
Test suite for dashboard formatters
DIRIME IMV System - Dashboard Tests
"""

import pytest
import sys
import os

# Add the dashboard path to sys.path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../RUNTIME/DASHBOARDS'))

try:
    from dashboard_formatter import (
        format_dashboard_widget, format_metric_card, format_alert_panel,
        mask_dashboard_data, format_system_health, format_activity_log
    )
    DASHBOARD_AVAILABLE = True
except ImportError:
    DASHBOARD_AVAILABLE = False
    # Mock classes for testing without dashboard dependencies
    def format_dashboard_widget(*args, **kwargs):
        return {"widget_id": args[0] if args else "test", "type": "metric"}
    def format_metric_card(*args, **kwargs):
        return {"metric": args[0] if args else "test", "value": 0}
    def format_alert_panel(*args, **kwargs):
        return {"alerts": []}
    def mask_dashboard_data(data, **kwargs):
        return data
    def format_system_health(*args, **kwargs):
        return {"status": "unknown"}
    def format_activity_log(*args, **kwargs):
        return {"activities": []}


class TestDashboardFormatter:
    """Test dashboard formatter functionality"""
    
    def test_format_dashboard_widget_basic(self):
        """Test basic dashboard widget formatting"""
        result = format_dashboard_widget("widget1", "System Status", {"status": "active"})
        assert result["widget_id"] == "widget1"
        assert result["title"] == "System Status"
        assert result["type"] == "metric"
        assert result["data"]["status"] == "active"
        assert "timestamp" in result
    
    def test_format_dashboard_widget_with_aliases(self):
        """Test dashboard widget with alias protection"""
        result = format_dashboard_widget("widget2", "LACHO Status", {"system": "LACHO"})
        assert result["title"] == "10197216LCH Status"
        assert result["data"]["system"] == "10197216LCH"
    
    def test_format_metric_card_basic(self):
        """Test basic metric card formatting"""
        result = format_metric_card("CPU Usage", 75.5, "%", "up")
        assert result["name"] == "CPU Usage"
        assert result["value"] == 75.5
        assert result["unit"] == "%"
        assert result["trend"] == "up"
        assert "timestamp" in result
    
    def test_format_metric_card_with_aliases(self):
        """Test metric card with alias protection"""
        result = format_metric_card("LACHO Load", 42, "req/s")
        assert result["name"] == "10197216LCH Load"
        assert result["value"] == 42
        assert result["unit"] == "req/s"
    
    def test_format_alert_panel_empty(self):
        """Test alert panel with no alerts"""
        result = format_alert_panel([])
        assert result["alerts"] == []
        assert result["total_count"] == 0
        assert result["critical_count"] == 0
        assert "timestamp" in result
    
    def test_format_alert_panel_with_alerts(self):
        """Test alert panel with alerts"""
        alerts = [
            {"severity": "critical", "message": "LACHO system down"},
            {"severity": "warning", "message": "DIRIME high load"}
        ]
        result = format_alert_panel(alerts)
        assert result["total_count"] == 2
        assert result["critical_count"] == 1
        assert "10197216LCH" in result["alerts"][0]["message"]
        assert "10197210DRM" in result["alerts"][1]["message"]
    
    def test_mask_dashboard_data(self):
        """Test dashboard data masking"""
        data = {
            "widgets": [
                {"title": "LACHO Status", "value": "active"},
                {"title": "DIRIME Load", "value": 85}
            ],
            "system": "LACHO"
        }
        result = mask_dashboard_data(data)
        # mask_dict only applies to values, not keys
        assert result["widgets"][0]["title"] == "10197216LCH Status"
        assert result["widgets"][1]["title"] == "10197210DRM Load"
        assert result["system"] == "10197216LCH"
    
    def test_format_system_health_all_healthy(self):
        """Test system health with all systems online"""
        systems = {"LACHO": "online", "DIRIME": "online", "ELPULSAR": "online"}
        result = format_system_health(systems)
        assert result["overall_status"] == "healthy"
        # mask_dict applies to values, not keys, so keys remain unchanged
        assert "LACHO" in result["systems"]
        assert "DIRIME" in result["systems"]
        assert "ELPULSAR" in result["systems"]
    
    def test_format_system_health_degraded(self):
        """Test system health with some systems offline"""
        systems = {"LACHO": "online", "DIRIME": "offline"}
        result = format_system_health(systems)
        assert result["overall_status"] == "degraded"
        # mask_dict applies to values, not keys, so keys remain unchanged
        assert "LACHO" in result["systems"]
        assert "DIRIME" in result["systems"]
    
    def test_format_activity_log_empty(self):
        """Test activity log with no activities"""
        result = format_activity_log([])
        assert result["activities"] == []
        assert result["total_count"] == 0
        assert "timestamp" in result
    
    def test_format_activity_log_with_activities(self):
        """Test activity log with activities"""
        activities = [
            {"action": "LACHO started", "user": "admin"},
            {"action": "DIRIME restarted", "user": "system"}
        ]
        result = format_activity_log(activities)
        assert result["total_count"] == 2
        assert "10197216LCH" in result["activities"][0]["action"]
        assert "10197210DRM" in result["activities"][1]["action"]
