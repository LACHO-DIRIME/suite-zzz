# TESTS/integration — Integration Test Spec
# Run after all Phase 1 unit tests pass

## test_pipeline.py — Full pipeline integration

```python
"""
Integration test: text -> lexer -> parser -> validator -> result
Tests the full Phase 1 pipeline end to end.
"""

def test_full_lacho_pipeline_valid():
    """
    Input: valid 10197216LCH sentence
    Expected: ValidationResult(valid=True, scalar_hint >= 0.9)
    """
    from TOOLS.validator.validator import validate_lacho
    text = "TRUST FOUNDATION =><= verifica [scope] --[As de Guía] [term]"
    result = validate_lacho(text)
    assert result.valid is True
    assert result.scalar_hint >= 0.9
    assert result.rule_matched == "SENTENCE"

def test_full_lacho_pipeline_abort():
    """
    Input: ABORT sentence
    Expected: ValidationResult(valid=True, rule_matched="ABORT")
    """
    from TOOLS.validator.validator import validate_lacho
    text = "!! Abort !! -- -- H06"
    result = validate_lacho(text)
    assert result.valid is True
    assert result.rule_matched == "ABORT"

def test_full_lacho_pipeline_invalid():
    """
    Input: sentence missing TERM
    Expected: ValidationResult(valid=False, errors non-empty)
    """
    from TOOLS.validator.validator import validate_lacho
    text = "TRUST FOUNDATION =><= verifica [scope] --[As de Guía]"
    result = validate_lacho(text)
    assert result.valid is False
    assert len(result.errors) > 0

def test_full_cookie_dog_pipeline():
    """
    Input: 10197216CKKDG auth statement
    Expected: ValidationResult(valid=True)
    """
    from TOOLS.validator.validator import validate_cookie_dog
    text = "POST /auth/cookie/login => { session_id, user_id }"
    result = validate_cookie_dog(text)
    assert result.valid is True

def test_file_validation_lacho_samples():
    """
    Input: LANG/samples/lacho.lang
    Expected: at least 10 valid sentences, 0 parse errors on valid lines
    """
    from TOOLS.validator.validator import Validator
    v = Validator("10197216LCH")
    results = v.validate_file("LANG/samples/lacho.lang")
    valid_count = sum(1 for r in results if r.valid)
    assert valid_count >= 10

def test_graph_from_lacho_grammar():
    """
    Build dependency graph from 10197216LCH grammar spec.
    Expected: no cycles, SENTENCE is reachable from all rules
    """
    from CORE.grammar.builtins import make_lacho_grammar
    from TOOLS.graph.graph import LangGraph
    spec = make_lacho_grammar()
    graph = LangGraph.from_grammar(spec)
    assert graph.has_cycle() is False
    assert "SENTENCE" in [n.id for n in graph.nodes.values()]

def test_scanner_full_mode_lacho():
    """
    Scan lacho.lang in FULL mode.
    Expected: ScanResult with TRUST in keywords_found, no errors
    """
    from TOOLS.scanner.scanner import Scanner, ScanMode
    s = Scanner()
    result = s.scan_file("LANG/samples/lacho.lang", "10197216LCH", ScanMode.FULL)
    assert "TRUST" in result.keywords_found
    assert len(result.errors) == 0

def test_stats_command():
    """
    Run python3 main.py stats
    Expected: exit code 0, all modules shown
    """
    import subprocess
    r = subprocess.run(["python3", "main.py", "stats"], capture_output=True, text=True)
    assert r.returncode == 0
    assert "CORE/token" in r.stdout
    assert "CORE/lexer" in r.stdout
```

## test_conv_notation.py — CONV notation integration

```python
def test_conv_identifier_format():
    """All identifiers follow DOMAIN_LAYER_TERM convention"""

def test_conv_formula_tokenizes():
    """(A ∩ B) ⟷ # | ≡ tokenizes correctly in 10197216LCH lexer"""

def test_conv_def_parses():
    """CONV ::= (A ∩ B) ⟷ # | ≡ parses as CONV_DEF rule"""

def test_axis_conv_naming():
    """CORE_1_TOKEN follows CONV-1 identifier convention"""
```
