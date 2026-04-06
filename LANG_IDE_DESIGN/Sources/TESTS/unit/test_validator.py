"""test_validator.py — validator unit tests."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
import pytest
from TOOLS.validator.validator import validate_lacho, validate_cookie_dog, Validator

VALID = "TRUST FOUNDATION =><= verifica [scope] --[As de Guía] [term]"

def test_validate_valid_lacho():
    r = validate_lacho(VALID)
    assert r.valid is True

def test_validate_empty_input():
    r = validate_lacho("")
    assert r.valid is False and any("empty" in e for e in r.errors)

def test_validate_missing_library():
    r = validate_lacho("FOO bar =><= verifica x --[Ballestrinque] [term]")
    assert r.valid is False

def test_validate_missing_bind():
    r = validate_lacho("TRUST FOUNDATION verifica [scope] --[As de Guía] [term]")
    assert r.valid is False

def test_validate_missing_term():
    r = validate_lacho("TRUST FOUNDATION =><= verifica [scope] --[As de Guía]")
    assert r.valid is False

def test_validate_scalar_hint_full():
    r = validate_lacho(VALID)
    assert r.scalar_hint is not None and r.scalar_hint > 0.8

def test_validate_scalar_hint_partial():
    r = validate_lacho("TRUST FOUNDATION =><= verifica [scope]")  # missing term + knot
    assert r.scalar_hint is not None and r.scalar_hint < 1.0

def test_validate_file(tmp_path):
    f = tmp_path / "test.lang"
    f.write_text(VALID + "\n" + VALID + "\n", encoding="utf-8")
    results = Validator("10197216LCH").validate_file(str(f))
    assert len(results) == 2

def test_validate_cookie_dog():
    r = validate_cookie_dog("POST /auth/login => { session_id }")
    assert r.valid is True
