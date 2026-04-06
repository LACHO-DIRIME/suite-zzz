import sys, os, pytest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
from pathlib import Path

BASE = Path(__file__).resolve().parents[4]
LACHO_DIR = BASE / "10197216LCH"

class TestLACHOCorpus:
    def test_lacho_dir_exists(self):
        assert LACHO_DIR.exists(), f"10197216LCH dir no encontrado: {LACHO_DIR}"

    def test_lacho_readme_exists(self):
        assert (LACHO_DIR / "README.md").exists()

    def test_scanner_one_file(self):
        """Scanner sobre UN archivo .md — bajo RAM."""
        from TOOLS.scanner.scanner import Scanner
        readme = LACHO_DIR / "README.md"
        if not readme.exists():
            pytest.skip("10197216LCH/README.md no disponible")
        s = Scanner()
        result = s.scan(str(readme), mode='LEXICAL')
        assert result is not None
