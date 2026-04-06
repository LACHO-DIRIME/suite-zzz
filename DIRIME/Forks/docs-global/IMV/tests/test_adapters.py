"""
Test suite for adapters
10197210DRM IMV System - Adapter Tests
"""

import pytest
from IMV.adapters.cli_adapter import (
    format_status_message, format_error_message, format_result_summary,
    format_dict_output, format_log_entry
)
from IMV.adapters.api_adapter import (
    format_api_response, format_error_response, format_list_response,
    mask_api_payload, format_system_info
)


class TestCLIAdapter:
    """Test CLI adapter functionality"""
    
    def test_format_status_message_basic(self):
        """Test basic status message formatting"""
        result = format_status_message("10197216LCH", "active")
        assert "10197216LCH" in result
        assert "active" in result
    
    def test_format_status_message_with_details(self):
        """Test status message with details"""
        result = format_status_message("10197210DRM", "running", "All systems operational")
        assert "10197210DRM" in result
        assert "running" in result
        assert "All systems operational" in result
    
    def test_format_error_message_basic(self):
        """Test basic error message formatting"""
        result = format_error_message("E001", "System error")
        assert "E001" in result
        assert "System error" in result
    
    def test_format_error_message_with_context(self):
        """Test error message with context"""
        result = format_error_message("E002", "Connection failed", "10197216LCH system")
        assert "E002" in result
        assert "Connection failed" in result
        assert "10197216LCH" in result
    
    def test_format_result_summary_success(self):
        """Test successful result summary"""
        result = format_result_summary("Import", 25, True)
        assert "Import" in result
        assert "SUCCESS" in result
        assert "25" in result
    
    def test_format_result_summary_failure(self):
        """Test failed result summary"""
        result = format_result_summary("Export", 10, False)
        assert "Export" in result
        assert "FAILED" in result
        assert "10" in result
    
    def test_format_dict_output(self):
        """Test dictionary output formatting"""
        data = {"system": "10197216LCH", "status": "active"}
        result = format_dict_output(data)
        assert result["system"] == "10197216LCH"
        assert result["status"] == "active"
    
    def test_format_log_entry(self):
        """Test log entry formatting"""
        result = format_log_entry("INFO", "10197216LCH", "System started")
        assert "INFO" in result
        assert "10197216LCH" in result
        assert "System started" in result


class TestAPIAdapter:
    """Test API adapter functionality"""
    
    def test_format_api_response_basic(self):
        """Test basic API response formatting"""
        result = format_api_response({"status": "ok"})
        assert result["status"] == "success"
        assert result["data"]["status"] == "ok"
        assert "timestamp" in result
    
    def test_format_api_response_with_aliases(self):
        """Test API response with alias protection"""
        result = format_api_response({"system": "10197216LCH"})
        assert result["data"]["system"] == "10197216LCH"
    
    def test_format_error_response_basic(self):
        """Test basic error response formatting"""
        result = format_error_response("API001", "Invalid request")
        assert result["status"] == "error"
        assert result["error_code"] == "API001"
        assert result["message"] == "Invalid request"
    
    def test_format_error_response_with_details(self):
        """Test error response with details"""
        details = {"field": "system", "value": "10197216LCH"}
        result = format_error_response("API002", "Validation error", details)
        assert result["status"] == "error"
        assert result["error_code"] == "API002"
        assert result["message"] == "Validation error"
        assert result["details"]["field"] == "system"
        assert result["details"]["value"] == "10197216LCH"
    
    def test_format_list_response_basic(self):
        """Test list response formatting"""
        items = [{"id": 1}, {"id": 2}]
        result = format_list_response(items, 2)
        assert result["status"] == "success"
        assert result["pagination"]["total"] == 2
        assert result["pagination"]["has_more"] == False
    
    def test_format_list_response_pagination(self):
        """Test list response pagination"""
        items = [{"id": i} for i in range(50)]
        result = format_list_response(items, 100, offset=0, limit=50)
        assert result["pagination"]["has_more"] == True
        assert result["pagination"]["total"] == 100
    
    def test_mask_api_payload(self):
        """Test API payload masking"""
        payload = {"system": "10197216LCH", "component": "10197210DRM"}
        result = mask_api_payload(payload)
        assert result["system"] == "10197216LCH"
        assert result["component"] == "10197210DRM"
    
    def test_format_system_info(self):
        """Test system info formatting"""
        result = format_system_info("10197216LCH", "v1.0.0", "online")
        assert result["system"] == "10197216LCH"
        assert result["version"] == "v1.0.0"
        assert result["status"] == "online"
