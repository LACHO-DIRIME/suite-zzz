"""test_grammar.py — grammar unit tests."""
import sys, json, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
import pytest
from CORE.grammar.grammar import GrammarSpec, GrammarRule, GrammarLoader
from CORE.grammar.builtins import make_lacho_grammar

def test_grammar_spec_creation():
    s = GrammarSpec("10197216LCH")
    assert s.lang_id == "10197216LCH"

def test_get_rule_exists():
    s = make_lacho_grammar()
    assert s.get_rule("SENTENCE") is not None

def test_get_rule_missing():
    assert make_lacho_grammar().get_rule("NONEXISTENT") is None

def test_add_rule():
    s = GrammarSpec("TEST")
    s.add_rule(GrammarRule("FOO", ["A","B"]))
    assert s.get_rule("FOO") is not None

def test_to_bnf_lacho():
    bnf = make_lacho_grammar().to_bnf()
    assert "SENTENCE" in bnf

def test_to_dict_serializable():
    d = make_lacho_grammar().to_dict()
    json.dumps(d)  # should not raise

def test_load_from_json():
    spec_path = Path(__file__).parent.parent.parent / "LANG/specs/lacho_spec.json"
    if spec_path.exists():
        s = GrammarLoader.load_from_json(str(spec_path))
        assert s.lang_id == "10197216LCH"

def test_save_to_json():
    s = make_lacho_grammar()
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False, mode="w") as f:
        path = f.name
    GrammarLoader.save_to_json(s, path)
    s2 = GrammarLoader.load_from_json(path)
    assert s2.lang_id == "10197216LCH"

def test_make_lacho_grammar():
    s = make_lacho_grammar()
    assert s.start_rule == "SENTENCE"

def test_lacho_grammar_keywords():
    assert "TRUST" in make_lacho_grammar().keywords
