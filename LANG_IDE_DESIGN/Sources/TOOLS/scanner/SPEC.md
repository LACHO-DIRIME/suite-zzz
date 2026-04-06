# TOOLS/scanner — SPEC.md
# Depends on: CORE/lexer, CORE/token, AXES/phase1/axis_scan_graph.py

## SCANNER — Multi-mode file and syntax scanner

### Interface

```python
class ScanMode(Enum):
    LEXICAL  = "LEXICAL"    # character-level scan
    SYNTAX   = "SYNTAX"     # token-level scan
    SEMANTIC = "SEMANTIC"   # meaning-level scan
    GRAPH    = "GRAPH"      # graph traversal scan
    FULL     = "FULL"       # all modes combined

class ScanResult:
    mode: ScanMode
    lang: str
    file_path: str | None
    text: str
    tokens_found: int
    keywords_found: list[str]
    identifiers_found: list[str]
    errors: list[str]
    warnings: list[str]
    graph_nodes: int           # populated in GRAPH mode
    cycle_detected: bool       # populated in GRAPH mode
    duration_ms: float

    def summary() -> str
    def to_dict() -> dict

class Scanner:
    def scan_text(text: str, lang: str, mode: ScanMode) -> ScanResult
    def scan_file(path: str, lang: str, mode: ScanMode) -> ScanResult
    def scan_directory(dir: str, lang: str, mode: ScanMode) -> list[ScanResult]
    def set_mode(mode: ScanMode)
```

## Files to create:
- TOOLS/scanner/scanner.py      ← Scanner, ScanResult, ScanMode
- TOOLS/scanner/__init__.py     ← exports: Scanner, ScanResult, ScanMode
- TESTS/unit/test_scanner.py    ← unit tests

## Test spec:

```python
def test_scan_lexical_simple()
def test_scan_syntax_lacho()
def test_scan_graph_no_cycle()
def test_scan_graph_with_cycle()
def test_scan_file_valid_path()
def test_scan_directory()
def test_scan_result_summary()
def test_scan_full_mode()
```
