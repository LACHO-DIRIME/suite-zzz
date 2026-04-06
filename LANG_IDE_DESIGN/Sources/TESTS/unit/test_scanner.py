"""
TESTS/unit/test_scanner.py
Unit tests for the scanner module
"""

import pytest
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from TOOLS.scanner.scanner import Scanner, ScanResult, ScanMode

class TestScanner:
    """Test cases for Scanner class"""
    
    def setup_method(self):
        """Setup for each test method"""
        self.scanner = Scanner()
        self.sample_python = """
def hello_world():
    # This is a comment
    name = "test"
    print(f"Hello, {name}!")
    return name
"""
        self.sample_lacho = """
def calculate_sum(a, b):
    # 10197216LCH function
    result = a + b
    return result
"""
    
    def test_scan_lexical_simple(self):
        """Test basic lexical scanning"""
        result = self.scanner.scan_text("hello world", "lacho", ScanMode.LEXICAL)
        
        assert result.mode == ScanMode.LEXICAL
        assert result.lang == "lacho"
        assert result.tokens_found > 0
        assert len(result.errors) == 0
        assert result.duration_ms >= 0
    
    def test_scan_syntax_lacho(self):
        """Test syntax scanning for 10197216LCH"""
        result = self.scanner.scan_text(self.sample_lacho, "lacho", ScanMode.SYNTAX)
        
        assert result.mode == ScanMode.SYNTAX
        assert result.lang == "lacho"
        assert len(result.keywords_found) > 0
        assert "def" in result.keywords_found
        assert len(result.identifiers_found) > 0
    
    def test_scan_graph_no_cycle(self):
        """Test graph scanning without cycles"""
        simple_text = "def main(): return 0"
        result = self.scanner.scan_text(simple_text, "lacho", ScanMode.GRAPH)
        
        assert result.mode == ScanMode.GRAPH
        assert result.graph_nodes >= 0
        assert result.cycle_detected == False
    
    def test_scan_graph_with_cycle(self):
        """Test graph scanning with potential cycles"""
        # Create text with many identifiers to trigger cycle detection
        complex_text = " ".join([f"var{i}" for i in range(15)])
        result = self.scanner.scan_text(complex_text, "lacho", ScanMode.GRAPH)
        
        assert result.mode == ScanMode.GRAPH
        assert result.graph_nodes > 0
        # Should detect cycle due to simple heuristic
        assert result.cycle_detected == True
    
    def test_scan_file_valid_path(self):
        """Test scanning a valid file"""
        # Create a temporary test file
        import tempfile
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(self.sample_python)
            temp_path = f.name
        
        try:
            result = self.scanner.scan_file(temp_path, "python", ScanMode.SYNTAX)
            
            assert result.mode == ScanMode.SYNTAX
            assert result.lang == "python"
            assert result.file_path == temp_path
            assert len(result.keywords_found) > 0
            assert "def" in result.keywords_found
        finally:
            os.unlink(temp_path)
    
    def test_scan_file_invalid_path(self):
        """Test scanning an invalid file path"""
        result = self.scanner.scan_file("/nonexistent/file.py", "python", ScanMode.SYNTAX)
        
        assert result.mode == ScanMode.SYNTAX
        assert result.lang == "python"
        assert len(result.errors) > 0
        assert "File error" in result.errors[0]
    
    def test_scan_directory(self):
        """Test scanning a directory"""
        import tempfile
        import shutil
        
        # Create temporary directory with test files
        temp_dir = tempfile.mkdtemp()
        try:
            # Create test files
            with open(os.path.join(temp_dir, "test1.py"), 'w') as f:
                f.write("def func1(): pass")
            
            with open(os.path.join(temp_dir, "test2.py"), 'w') as f:
                f.write("def func2(): return 0")
            
            with open(os.path.join(temp_dir, "readme.txt"), 'w') as f:
                f.write("This is not a source file")
            
            results = self.scanner.scan_directory(temp_dir, "python", ScanMode.SYNTAX)
            
            assert len(results) >= 2  # At least 2 Python files
            assert all(r.mode == ScanMode.SYNTAX for r in results)
            assert all(r.lang == "python" for r in results)
            
        finally:
            shutil.rmtree(temp_dir)
    
    def test_scan_result_summary(self):
        """Test scan result summary"""
        result = self.scanner.scan_text("def test(): pass", "python", ScanMode.SYNTAX)
        summary = result.summary()
        
        assert "SYNTAX" in summary
        assert "python" in summary
        assert "tokens" in summary
        assert "keywords" in summary
        assert "ms" in summary
    
    def test_scan_full_mode(self):
        """Test full scanning mode"""
        result = self.scanner.scan_text(self.sample_python, "python", ScanMode.FULL)
        
        assert result.mode == ScanMode.FULL
        assert result.tokens_found > 0
        assert len(result.keywords_found) > 0
        assert len(result.identifiers_found) > 0
        assert result.graph_nodes >= 0
    
    def test_unsupported_language(self):
        """Test scanning with unsupported language"""
        with pytest.raises(ValueError):
            self.scanner.scan_text("test", "unsupported", ScanMode.SYNTAX)
    
    def test_set_mode(self):
        """Test setting scanner mode"""
        self.scanner.set_mode(ScanMode.LEXICAL)
        assert self.scanner.current_mode == ScanMode.LEXICAL
        
        self.scanner.set_mode(ScanMode.FULL)
        assert self.scanner.current_mode == ScanMode.FULL
    
    def test_scan_result_to_dict(self):
        """Test converting scan result to dictionary"""
        result = self.scanner.scan_text("test", "lacho", ScanMode.LEXICAL)
        result_dict = result.to_dict()
        
        assert "mode" in result_dict
        assert "lang" in result_dict
        assert "tokens_found" in result_dict
        assert "duration_ms" in result_dict
        assert result_dict["mode"] == "LEXICAL"
        assert result_dict["lang"] == "lacho"
    
    def test_semantic_warnings(self):
        """Test semantic analysis warnings"""
        text_with_todos = """
def function():
    # TODO: implement this
    print("test")
    # FIXME: fix this later
"""
        result = self.scanner.scan_text(text_with_todos, "python", ScanMode.SEMANTIC)
        
        assert len(result.warnings) > 0
        assert any("TODO" in warning for warning in result.warnings)
        assert any("FIXME" in warning for warning in result.warnings)

    def test_scan_lacho_corpus_lexical(self):
        """Scanner procesa corpus 10197216LCH real en modo LEXICAL."""
        import os
        corpus = os.path.join(
            os.path.dirname(__file__),
            '../../../../SEUDOCODIGO/_lawcode/LAWSCODEWORLDWIDEWEB/AXIS SINTATICA/10197216LCH'
        )
        if not os.path.exists(corpus):
            pytest.skip("corpus 10197216LCH no encontrado")
        s = Scanner()
        result = s.scan(corpus, mode='LEXICAL')
        self.assertIsInstance(result, dict)
        files = result.get('files_scanned', result.get('file_count', 0))
        self.assertGreater(files, 0, "debe escanear al menos 1 archivo")

if __name__ == "__main__":
    pytest.main([__file__])
