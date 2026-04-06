"""LANG_DESIGN_IDE — TOOLS/validator/rules.py — RULE_1 through RULE_9."""
from __future__ import annotations
import re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

LACHO_LIBRARIES = ["TRUST","SAMU","CRYPTO","GATE","STACKING",
                   "WORK","SOCIAL","METHOD","ACTIVITY","COGNITIVO"]

def rule_1_not_empty(text: str) -> tuple[bool, str]:
    return (False, "empty input") if not text.strip() else (True, "")

def rule_2_lexer_ok(text: str) -> tuple[bool, str]:
    try:
        from CORE.lexer.rules import make_lacho_lexer
        make_lacho_lexer().tokenize(text)
        return True, ""
    except Exception as e:
        return False, f"LexerError: {e}"

def rule_3_min_tokens(text: str) -> tuple[bool, str]:
    tokens = [t for t in text.strip().split() if t]
    return (True, "") if len(tokens) >= 6 else (False, f"only {len(tokens)} tokens, need 6")

def rule_4_valid_library(text: str) -> tuple[bool, str]:
    first = text.strip().split()[0] if text.strip() else ""
    return (True, "") if first in LACHO_LIBRARIES else (False, f"'{first}' is not a valid LIBRARY")

def rule_5_has_bind(text: str) -> tuple[bool, str]:
    return (True, "") if "=><=".strip() in text else (False, "missing BIND '=><='")

def rule_6_has_term(text: str) -> tuple[bool, str]:
    return (True, "") if re.search(r'\[term\]', text, re.IGNORECASE) else (False, "missing [term]")

def rule_7_has_knot(text: str) -> tuple[bool, str]:
    return (True, "") if re.search(r'--\[[^\]]+\]', text) else (False, "missing KNOT '--[...]'")

def rule_8_parser_ok(text: str, lang_id: str = "10197216LCH") -> tuple[bool, str]:
    try:
        from CORE.lexer.rules import make_lacho_lexer
        from CORE.grammar.builtins import make_lacho_grammar
        from CORE.parser.parser import Parser
        stream = make_lacho_lexer().tokenize(text)
        result = Parser(make_lacho_grammar()).parse(stream)
        return (True, "") if result.success else (False, "; ".join(e.message for e in result.errors))
    except Exception as e:
        return False, str(e)

def rule_9_compute_scalar(results: list[bool]) -> float:
    return round(sum(results) / len(results), 3) if results else 0.0
