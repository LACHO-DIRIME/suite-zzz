"""
Test suite for aliases.py
10197210DRM IMV System - Alias Protection Tests
"""

import pytest
from IMV.core.aliases import apply_aliases, with_alias, mask_dict, ALIAS_MAP


class TestAliasMapping:
    """Test alias mapping functionality"""
    
    def test_single_alias_replacement(self):
        """Test single name replacement"""
        result = apply_aliases("10197216LCH")
        assert result == "10197216LCH"
    
    def test_multiple_alias_replacement(self):
        """Test multiple names in same string"""
        result = apply_aliases("Sistema 10197216LCH activo, 10197210DRM respondiendo")
        assert result == "Sistema 10197216LCH activo, 10197210DRM respondiendo"
    
    def test_no_alias_found(self):
        """Test string with no aliases"""
        result = apply_aliases("Generic system message")
        assert result == "Generic system message"
    
    def test_url_alias(self):
        """Test URL alias replacement"""
        result = apply_aliases("25051810.ar")
        assert result == "25051810.ar"
    
    def test_case_sensitive_replacement(self):
        """Test case sensitivity"""
        result = apply_aliases("lacho")  # lowercase
        assert result == "lacho"  # should not replace


class TestWithAliasDecorator:
    """Test @with_alias decorator"""
    
    def test_decorator_on_string_return(self):
        @with_alias
        def test_function():
            return "10197216LCH system active"
        
        result = test_function()
        assert result == "10197216LCH system active"
    
    def test_decorator_on_non_string_return(self):
        @with_alias
        def test_function():
            return {"status": "ok"}
        
        result = test_function()
        assert result == {"status": "ok"}
    
    def test_decorator_with_arguments(self):
        @with_alias
        def format_message(system: str, status: str) -> str:
            return f"{system}: {status}"
        
        result = format_message("10197216LCH", "active")
        assert result == "10197216LCH: active"


class TestMaskDict:
    """Test mask_dict function"""
    
    def test_simple_dict_masking(self):
        data = {"system": "10197216LCH", "status": "active"}
        result = mask_dict(data)
        expected = {"system": "10197216LCH", "status": "active"}
        assert result == expected
    
    def test_nested_dict_masking(self):
        data = {
            "system": "10197216LCH",
            "details": {
                "component": "10197210DRM",
                "status": "running"
            }
        }
        result = mask_dict(data)
        expected = {
            "system": "10197216LCH",
            "details": {
                "component": "10197210DRM",
                "status": "running"
            }
        }
        assert result == expected
    
    def test_list_in_dict_masking(self):
        data = {"systems": ["10197216LCH", "10197210DRM", "generic"]}
        result = mask_dict(data)
        expected = {"systems": ["10197216LCH", "10197210DRM", "generic"]}
        assert result == expected
    
    def test_non_string_values_unchanged(self):
        data = {"count": 42, "active": True, "ratio": 3.14}
        result = mask_dict(data)
        assert result == data


class TestAliasMapCompleteness:
    """Test that required aliases are present"""
    
    def test_required_aliases_present(self):
        """Test that all required aliases are in ALIAS_MAP"""
        required_aliases = [
            "10197216LCH", "10197210DRM", "10197216LPSR", "10197216KLL", "10197216NR",
            "10197216BLVR", "10197216TNDL", "10197216CRL", "CHALTÉN", "10197216BRRS",
            "10197216CKKDG", "25051810.ar"
        ]
        
        for alias in required_aliases:
            assert alias in ALIAS_MAP, f"Missing alias: {alias}"
    
    def test_alias_format(self):
        """Test that aliases follow expected format"""
        for key, value in ALIAS_MAP.items():
            assert isinstance(key, str), f"Alias key must be string: {key}"
            assert isinstance(value, str), f"Alias value must be string: {value}"
            assert len(value) > 0, f"Alias value cannot be empty for key: {key}"


class TestEdgeCases:
    """Test edge cases and error conditions"""
    
    def test_empty_string(self):
        """Test empty string handling"""
        result = apply_aliases("")
        assert result == ""
    
    def test_only_special_characters(self):
        """Test string with only special characters"""
        result = apply_aliases("!@#$%^&*()")
        assert result == "!@#$%^&*()"
    
    def test_partial_matches_not_replaced(self):
        """Test that partial matches are not replaced"""
        result = apply_aliases("LACHO_SYSTEM")  # 10197216LCH is substring
        # Should not replace partial match
        assert "10197216LCH" in result or "10197216LCH" in result
