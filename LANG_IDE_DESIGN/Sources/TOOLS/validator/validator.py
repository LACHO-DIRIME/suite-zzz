"""
LANG_DESIGN_IDE — TOOLS/validator/validator.py
Full pipeline: text → ValidationResult. Phase 1 Step 5.
"""
from __future__ import annotations
import sys
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from CORE.parser.ast import ASTNode
from TOOLS.validator.rules import (
    rule_1_not_empty, rule_2_lexer_ok, rule_3_min_tokens,
    rule_4_valid_library, rule_5_has_bind, rule_6_has_term,
    rule_7_has_knot, rule_8_parser_ok, rule_9_compute_scalar
)


@dataclass
class ValidationResult:
    valid: bool
    lang: str
    input_text: str
    token_count: int = 0
    ast: Optional[ASTNode] = None
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    rule_matched: Optional[str] = None
    scalar_hint: Optional[float] = None

    def summary(self) -> str:
        status = "VALID" if self.valid else "INVALID"
        errs = f" | {'; '.join(self.errors[:2])}" if self.errors else ""
        return f"[{status}] {self.lang} S={self.scalar_hint}{errs}"

    def to_dict(self) -> dict:
        return {"valid": self.valid, "lang": self.lang, "input": self.input_text,
                "token_count": self.token_count, "errors": self.errors,
                "warnings": self.warnings, "rule_matched": self.rule_matched,
                "scalar_hint": self.scalar_hint}


class Validator:
    def __init__(self, lang_id: str = "10197216LCH"):
        self.lang_id = lang_id

    def set_lang(self, lang_id: str):
        self.lang_id = lang_id

    def validate(self, text: str) -> ValidationResult:
        errors: list[str] = []
        passes: list[bool] = []

        def check(ok: bool, msg: str):
            passes.append(ok)
            if not ok:
                errors.append(msg)

        r1, m1 = rule_1_not_empty(text);     check(r1, m1)
        r2, m2 = rule_2_lexer_ok(text);      check(r2, m2)
        r3, m3 = rule_3_min_tokens(text);    check(r3, m3)
        r4, m4 = rule_4_valid_library(text); check(r4, m4)
        r5, m5 = rule_5_has_bind(text);      check(r5, m5)
        r6, m6 = rule_6_has_term(text);      check(r6, m6)
        r7, m7 = rule_7_has_knot(text);      check(r7, m7)
        r8, m8 = rule_8_parser_ok(text, self.lang_id); check(r8, m8)
        scalar = rule_9_compute_scalar(passes)
        passes.append(scalar >= 0.8)

        token_count = len([t for t in text.strip().split() if t])
        valid = all(passes[:8]) and len(errors) == 0

        # AST from parser
        ast_node = None
        if r1 and r2:
            try:
                from CORE.lexer.rules import make_lacho_lexer
                from CORE.grammar.builtins import make_lacho_grammar
                from CORE.parser.parser import Parser
                stream = make_lacho_lexer().tokenize(text)
                result = Parser(make_lacho_grammar()).parse(stream)
                ast_node = result.ast
            except Exception:
                pass

        return ValidationResult(
            valid=valid, lang=self.lang_id, input_text=text,
            token_count=token_count, ast=ast_node,
            errors=[e for e in errors if e],
            rule_matched="SENTENCE" if valid else None,
            scalar_hint=rule_9_compute_scalar(passes)
        )

    def validate_file(self, path: str) -> list[ValidationResult]:
        lines = Path(path).read_text(encoding="utf-8").splitlines()
        return [self.validate(line) for line in lines if line.strip()]

    def add_grammar(self, spec):
        pass  # extensible hook


def validate_lacho(text: str) -> ValidationResult:
    """Convenience — primary 10197216LCH validation entry point."""
    return Validator("10197216LCH").validate(text)


def validate_cookie_dog(text: str) -> ValidationResult:
    """Convenience — 10197216CKKDG validation."""
    v = Validator("10197216CKKDG")
    # Basic rules: has => and response type
    errors = []
    if "=>" not in text:
        errors.append("missing '=>' operator")
    scalar = 1.0 if not errors else 0.5
    return ValidationResult(
        valid=len(errors) == 0, lang="10197216CKKDG", input_text=text,
        errors=errors, scalar_hint=scalar,
        rule_matched="AUTH_STMT" if not errors else None
    )
