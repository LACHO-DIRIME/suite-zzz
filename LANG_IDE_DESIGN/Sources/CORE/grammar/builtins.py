"""
LANG_DESIGN_IDE — CORE/grammar/builtins.py
Built-in grammar factories for 10197216LCH and 10197216CKKDG.
"""
from __future__ import annotations
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from CORE.grammar.grammar import GrammarSpec, GrammarRule


def make_lacho_grammar() -> GrammarSpec:
    spec = GrammarSpec(
        lang_id="10197216LCH", version="1.0", start_rule="SENTENCE",
        keywords=["TRUST","SAMU","CRYPTO","GATE","STACKING",
                  "WORK","SOCIAL","METHOD","ACTIVITY","COGNITIVO","THEATER","RUNNER","10197216KLL"],
        operators=["=><=","=>","<=","--[","!!","∩","≡","::=","⟷"],
        delimiters=["[","]","(",")","{","}","/*","*/","//"],
    )
    spec.add_rule(GrammarRule("SENTENCE",
        ["LIBRARY","SUBJECT","BIND","VERB","OBJECT","KNOT","TERM"],
        description="Canonical 10197216LCH sentence — 6 mandatory slots"))
    spec.add_rule(GrammarRule("LIBRARY",["KEYWORD"],
        description="One of the 9 sovereign libraries"))
    spec.add_rule(GrammarRule("BIND",["=><="],
        description="Sovereign binding operator"))
    spec.add_rule(GrammarRule("KNOT",["--[","KNOT_TYPE","]"],
        description="Knot type: As de Guía | Ballestrinque | ⊗ | Corredizo"))
    spec.add_rule(GrammarRule("TERM",["[","IDENTIFIER","]"],
        description="Active sovereign term — required for execution"))
    spec.add_rule(GrammarRule("ABORT",["!!","Abort","!!"],
        optional=["--","--","IDENTIFIER"],
        description="Abort gate — halts execution"))
    return spec


def make_cookie_dog_grammar() -> GrammarSpec:
    spec = GrammarSpec(
        lang_id="10197216CKKDG", version="1.0", start_rule="AUTH_STMT",
        keywords=["NEVER_TRUST","ALWAYS_VERIFY","LEAST_PRIVILEGE","generate","POST","GET"],
        operators=["=>","∩"],
        delimiters=["(",")","{","}"],
    )
    spec.add_rule(GrammarRule("AUTH_STMT",["METHOD","PATH","=>","RESPONSE_TYPE"],
        description="Auth statement"))
    spec.add_rule(GrammarRule("ZERO_TRUST",
        ["NEVER_TRUST","∩","ALWAYS_VERIFY","∩","LEAST_PRIVILEGE"],
        description="Zero-trust policy declaration"))
    spec.add_rule(GrammarRule("COOKIE",
        ["generate","(","SESSION_ID",")","->","COOKIE_FLAGS"],
        description="Cookie generation statement"))
    return spec
