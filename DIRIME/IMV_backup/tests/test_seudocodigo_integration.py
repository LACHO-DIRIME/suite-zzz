"""
Test suite for SEUDOCODIGO integration bridge
10197210DRM IMV System - SEUDOCODIGO Corpus Integration Tests
"""

import pytest
from pathlib import Path
from unittest.mock import patch, MagicMock
from INTEGRATION.seudocodigo_bridge import SeudocodigoBridge, seudocodigo_bridge


class TestSeudocodigoBridge:
    """Test SEUDOCODIGO bridge functionality"""
    
    def setup_method(self):
        """Setup for each test"""
        self.bridge = SeudocodigoBridge()
    
    def test_bridge_initialization(self):
        """Test bridge initialization"""
        assert self.bridge.seudocodigo_path is not None
        assert self.bridge.indices_path is not None
        assert self.bridge.seudocodigo_path.name == "SEUDOCODIGO"
    
    def test_validate_alias_consistency_file_exists(self):
        """Test alias validation when indices file exists"""
        # This test will work if the actual SEUDOCODIGO directory exists
        result = self.bridge.validate_alias_consistency()
        
        if result["status"] == "success":
            assert "seudocodigo_count" in result
            assert "imv_count" in result
            assert "differences" in result
            assert "is_consistent" in result
        else:
            # Expected if SEUDOCODIGO directory doesn't exist in test environment
            assert result["status"] == "error"
            assert "not found" in result["message"]
    
    @patch('pathlib.Path.exists')
    def test_validate_alias_consistency_file_missing(self, mock_exists):
        """Test alias validation when indices file is missing"""
        mock_exists.return_value = False
        
        result = self.bridge.validate_alias_consistency()
        
        assert result["status"] == "error"
        assert "not found" in result["message"]
    
    @patch('pathlib.Path.exists')
    @patch('pathlib.Path.read_text')
    def test_validate_alias_consistency_success(self, mock_read, mock_exists):
        """Test successful alias validation"""
        mock_exists.return_value = True
        mock_read.return_value = """
# ÍNDICES DE GAPS PARA PROTECTOR INTEGRADOR
[ALIAS_MAP:10197216LCH=>10197216LCH]
[ALIAS_MAP:10197210DRM=>10197210DRM]
[ALIAS_MAP:10197216LPSR=>10197216LPSR]
"""
        
        result = self.bridge.validate_alias_consistency()
        
        assert result["status"] == "success"
        assert result["seudocodigo_count"] == 3
        assert result["imv_count"] > 0
        assert "differences" in result
    
    def test_import_indices_gaps_file_exists(self):
        """Test importing indices when file exists"""
        result = self.bridge.import_indices_gaps()
        
        if result["status"] == "success":
            assert "sections" in result
            assert "total_lines" in result
            assert "file_size" in result
        else:
            assert result["status"] == "error"
    
    @patch('pathlib.Path.exists')
    def test_import_indices_gaps_file_missing(self, mock_exists):
        """Test importing indices when file is missing"""
        mock_exists.return_value = False
        
        result = self.bridge.import_indices_gaps()
        
        assert result["status"] == "error"
        assert "not found" in result["message"]
    
    @patch('pathlib.Path.exists')
    @patch('pathlib.Path.read_text')
    def test_import_indices_gaps_success(self, mock_read, mock_exists):
        """Test successful indices import"""
        mock_exists.return_value = True
        mock_read.return_value = """
## ══ MAPEO DE ALIAS PROTECTOR INTEGRADOR ═══════════════════════════════════════════
[ALIAS_MAP:10197216LCH=>10197216LCH]
[ALIAS_MAP:10197210DRM=>10197210DRM]

## ══ OTRA SECCIÓN ═══════════════════════════════════════════
Content here
"""
        
        result = self.bridge.import_indices_gaps()
        
        assert result["status"] == "success"
        assert "sections" in result
        assert len(result["sections"]) >= 1
        assert result["total_lines"] > 0
        assert result["file_size"] > 0
    
    def test_get_lexical_keywords(self):
        """Test getting lexical keywords"""
        result = self.bridge.get_lexical_keywords()
        
        assert result["status"] == "success"
        assert "keywords_files" in result
        assert "total_files" in result
        
        # Check structure of keywords data
        for filename, data in result["keywords_files"].items():
            assert "exists" in data
            if data["exists"]:
                assert "size" in data
                assert "lines" in data
            else:
                assert "path" in data
    
    def test_prepare_corpus_integration(self):
        """Test corpus integration preparation"""
        result = self.bridge.prepare_corpus_integration()
        
        assert result["status"] == "success"
        assert "corpus_status" in result
        assert "integration_ready" in result
        
        # Check corpus status structure
        for dir_name, status in result["corpus_status"].items():
            assert "exists" in status
            assert "path" in status
            if status["exists"]:
                assert "is_directory" in status
                assert "file_count" in status
                assert "total_size" in status


class TestGlobalSeudocodigoBridge:
    """Test global SEUDOCODIGO bridge instance"""
    
    def test_global_instance_exists(self):
        """Test that global bridge instance exists"""
        assert seudocodigo_bridge is not None
        assert isinstance(seudocodigo_bridge, SeudocodigoBridge)
    
    def test_global_bridge_initialization(self):
        """Test global bridge initialization"""
        assert seudocodigo_bridge.seudocodigo_path is not None
        assert seudocodigo_bridge.indices_path is not None


class TestAliasConsistencyValidation:
    """Test specific alias consistency scenarios"""
    
    def setup_method(self):
        """Setup for each test"""
        self.bridge = SeudocodigoBridge()
    
    @patch('pathlib.Path.exists')
    @patch('pathlib.Path.read_text')
    def test_alias_consistency_perfect_match(self, mock_read, mock_exists):
        """Test when SEUDOCODIGO and IMV aliases match perfectly"""
        mock_exists.return_value = True
        
        # Create matching aliases
        from IMV.core.aliases import ALIAS_MAP
        alias_lines = []
        for key, value in ALIAS_MAP.items():
            alias_lines.append(f"[ALIAS_MAP:{key}=>{value}]")
        
        mock_read.return_value = "\n".join(["# Header"] + alias_lines)
        
        result = self.bridge.validate_alias_consistency()
        
        assert result["status"] == "success"
        assert result["is_consistent"] == True
        assert len(result["differences"]) == 0
    
    @patch('pathlib.Path.exists')
    @patch('pathlib.Path.read_text')
    def test_alias_consistency_with_differences(self, mock_read, mock_exists):
        """Test when there are differences between SEUDOCODIGO and IMV aliases"""
        mock_exists.return_value = True
        mock_read.return_value = """
[ALIAS_MAP:10197216LCH=>10197216LCH]
[ALIAS_MAP:DIFFERENT=>999999DIFF]
"""
        
        result = self.bridge.validate_alias_consistency()
        
        assert result["status"] == "success"
        assert result["is_consistent"] == False
        assert len(result["differences"]) > 0
        
        # Should detect the different alias
        assert "extra_in_imv" in str(result["differences"]) or "missing_in_imv" in str(result["differences"])
