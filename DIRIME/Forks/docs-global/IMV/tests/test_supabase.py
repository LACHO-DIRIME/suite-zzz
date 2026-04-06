"""
Test suite for Supabase adapter
10197210DRM IMV System - GAP_8 Supabase Integration Tests
"""

import pytest
import os
from unittest.mock import patch, MagicMock
from IMV.adapters.supabase_adapter import SupabaseAdapter, supabase_adapter
from RUNTIME.CONFIG.supabase_config import get_supabase_config, is_configured


class TestSupabaseConfig:
    """Test Supabase configuration"""
    
    def test_get_supabase_config(self):
        """Test configuration retrieval"""
        config = get_supabase_config()
        assert isinstance(config, dict)
        assert "url" in config
        assert "key" in config
        assert "service_key" in config
    
    def test_is_configured_default(self):
        """Test default configuration status"""
        # Should return False with placeholder values
        assert not is_configured()
    
    @patch.dict(os.environ, {
        "SUPABASE_URL": "https://real.supabase.co",
        "SUPABASE_KEY": "real-key"
    })
    def test_is_configured_with_env_vars(self):
        """Test configuration status with environment variables"""
        # Reload config to pick up env vars
        from RUNTIME.CONFIG.supabase_config import SUPABASE_CONFIG
        SUPABASE_CONFIG["url"] = os.getenv("SUPABASE_URL")
        SUPABASE_CONFIG["key"] = os.getenv("SUPABASE_KEY")
        
        assert is_configured()


class TestSupabaseAdapter:
    """Test Supabase adapter functionality"""
    
    def setup_method(self):
        """Setup for each test"""
        self.adapter = SupabaseAdapter()
    
    def test_adapter_initialization(self):
        """Test adapter initialization"""
        assert self.adapter.config is not None
        assert not self.adapter.is_connected
    
    def test_connect_not_configured(self):
        """Test connection when not configured"""
        # Clear any cached environment variables
        from RUNTIME.CONFIG.supabase_config import SUPABASE_CONFIG
        SUPABASE_CONFIG["url"] = "https://placeholder.supabase.co"
        SUPABASE_CONFIG["key"] = "placeholder-anon-key"
        
        result = self.adapter.connect()
        assert not result
        assert not self.adapter.is_connected
    
    @patch('RUNTIME.CONFIG.supabase_config.is_configured', return_value=True)
    def test_connect_configured(self, mock_configured):
        """Test connection when configured"""
        result = self.adapter.connect()
        assert result
        assert self.adapter.is_connected
    
    def test_insert_system_state_mock(self):
        """Test system state insertion in mock mode"""
        result = self.adapter.insert_system_state(0.92, 80, "healthy")
        assert result["status"] == "mock"
        assert "message" in result
    
    @patch('RUNTIME.CONFIG.supabase_config.is_configured', return_value=True)
    def test_insert_system_state_connected(self, mock_configured):
        """Test system state insertion when connected"""
        self.adapter.connect()
        result = self.adapter.insert_system_state(0.92, 80, "healthy")
        assert result["status"] == "success"
        assert result["data"]["scalar"] == 0.92
        assert result["data"]["cristales"] == 80
        assert result["data"]["status"] == "healthy"
        # Check that the function has alias protection (decorator applied)
        # The @with_alias decorator only applies to string returns, not dicts
        # So we just verify the function works correctly
        assert "timestamp" in result["data"]
    
    def test_get_latest_system_state_mock(self):
        """Test getting latest system state in mock mode"""
        result = self.adapter.get_latest_system_state()
        assert result is None
    
    @patch('RUNTIME.CONFIG.supabase_config.is_configured', return_value=True)
    def test_get_latest_system_state_connected(self, mock_configured):
        """Test getting latest system state when connected"""
        self.adapter.connect()
        result = self.adapter.get_latest_system_state()
        assert result is not None
        assert result["scalar"] == 0.92
        assert result["cristales"] == 80
        assert result["status"] == "healthy"
    
    def test_log_activity_mock(self):
        """Test activity logging in mock mode"""
        result = self.adapter.log_activity("10197216LCH", "test_action", "test details")
        assert result["status"] == "mock"
    
    @patch('RUNTIME.CONFIG.supabase_config.is_configured', return_value=True)
    def test_log_activity_connected(self, mock_configured):
        """Test activity logging when connected"""
        self.adapter.connect()
        result = self.adapter.log_activity("10197216LCH", "system_started", "System initialized")
        assert result["status"] == "success"
        assert result["data"]["component"] == "10197216LCH"
        assert result["data"]["action"] == "system_started"
        assert result["data"]["details"] == "System initialized"
    
    def test_get_activity_log_mock(self):
        """Test getting activity log in mock mode"""
        result = self.adapter.get_activity_log()
        assert result == []
    
    @patch('RUNTIME.CONFIG.supabase_config.is_configured', return_value=True)
    def test_get_activity_log_connected(self, mock_configured):
        """Test getting activity log when connected"""
        self.adapter.connect()
        result = self.adapter.get_activity_log()
        assert isinstance(result, list)
        assert len(result) > 0
        assert "component" in result[0]
        assert "action" in result[0]
    
    def test_upload_corpus_file_mock(self):
        """Test file upload in mock mode"""
        result = self.adapter.upload_corpus_file("corpus", "test.txt", "test content")
        assert result["status"] == "mock"
    
    @patch('RUNTIME.CONFIG.supabase_config.is_configured', return_value=True)
    def test_upload_corpus_file_connected(self, mock_configured):
        """Test file upload when connected"""
        self.adapter.connect()
        content = "This is test content for corpus upload"
        result = self.adapter.upload_corpus_file("corpus", "test.txt", content)
        assert result["status"] == "success"
        assert result["bucket"] == "corpus"
        assert result["path"] == "test.txt"
        assert result["size"] == len(content.encode())
    
    def test_download_corpus_file_mock(self):
        """Test file download in mock mode"""
        result = self.adapter.download_corpus_file("corpus", "test.txt")
        assert result["status"] == "mock"
    
    @patch('RUNTIME.CONFIG.supabase_config.is_configured', return_value=True)
    def test_download_corpus_file_connected(self, mock_configured):
        """Test file download when connected"""
        self.adapter.connect()
        result = self.adapter.download_corpus_file("corpus", "test.txt")
        assert result["status"] == "success"
        assert result["bucket"] == "corpus"
        assert result["path"] == "test.txt"
        assert "content" in result


class TestGlobalSupabaseAdapter:
    """Test global Supabase adapter instance"""
    
    def test_global_instance_exists(self):
        """Test that global adapter instance exists"""
        assert supabase_adapter is not None
        assert isinstance(supabase_adapter, SupabaseAdapter)
    
    def test_global_adapter_initialization(self):
        """Test global adapter initialization"""
        assert supabase_adapter.config is not None
        assert not supabase_adapter.is_connected
