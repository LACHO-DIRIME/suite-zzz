"""LANG_DESIGN_IDE — CORE/parser/parser.py — TokenStream → AST. Phase 1 Step 4."""
from __future__ import annotations
import sys
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from CORE.token.token import Token, TokenType, TokenStream, ParseError
from CORE.grammar.grammar import GrammarSpec
from CORE.parser.ast import ASTNode


@dataclass
class ParseResult:
    success: bool
    ast: Optional[ASTNode] = None
    errors: list[ParseError] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    lang: str = "GENERIC"
    rule_used: str = ""


class Parser:
    def __init__(self, grammar: GrammarSpec):
        self.grammar = grammar
        self._stream: Optional[TokenStream] = None

    def reset(self):
        self._stream = None

    def parse(self, stream: TokenStream) -> ParseResult:
        self._stream = stream
        lang = self.grammar.lang_id
        tokens = [t for t in stream.tokens
                  if t.type not in (TokenType.WHITESPACE, TokenType.NEWLINE, TokenType.EOF)]
        if not tokens:
            return ParseResult(False, errors=[
                ParseError("Empty token stream", 0, 0)], lang=lang)

        root = ASTNode(type="SENTENCE", lang=lang,
                       line=tokens[0].line, col=tokens[0].col)
        errors: list[ParseError] = []
        warnings: list[str] = []

        # Extract key elements by scanning tokens
        values = [t.value for t in tokens]
        text = " ".join(values)

        # LIBRARY
        lib_token = tokens[0]
        lacho_libraries = ["TRUST","SAMU","CRYPTO","GATE","STACKING",
                           "WORK","SOCIAL","METHOD","ACTIVITY","COGNITIVO"]
        if lib_token.value in lacho_libraries:
            root.children.append(ASTNode("LIBRARY", lib_token.value,
                                         lang=lang, line=lib_token.line))
        else:
            errors.append(ParseError(
                f"Expected LIBRARY keyword, got '{lib_token.value}'",
                lib_token.line, lib_token.col, lib_token, "LIBRARY"))

        # BIND check
        if "=><=".strip() not in text:
            errors.append(ParseError("Missing BIND operator '=><='", 0, 0, rule="BIND"))
        else:
            root.children.append(ASTNode("BIND", "=><=", lang=lang))

        # TERM check
        import re
        term_m = re.search(r'\[term\]', text, re.IGNORECASE)
        if term_m:
            root.children.append(ASTNode("TERM", "[term]", lang=lang))
        else:
            errors.append(ParseError("Missing TERM '[term]'", 0, 0, rule="TERM"))

        # KNOT check
        knot_m = re.search(r'--\[([^\]]+)\]', text)
        if knot_m:
            root.children.append(ASTNode("KNOT", knot_m.group(1), lang=lang))
        elif "!! Abort !!" in text or "!!Abort!!" in text:
            root = ASTNode("ABORT", text, lang=lang)
            return ParseResult(True, ast=root, lang=lang, rule_used="ABORT")
        else:
            errors.append(ParseError("Missing KNOT '--[...]'", 0, 0, rule="KNOT"))

        success = len(errors) == 0
        return ParseResult(success=success, ast=root if success else None,
                           errors=errors, warnings=warnings,
                           lang=lang, rule_used="SENTENCE")

    def parse_rule(self, name: str, stream: TokenStream) -> Optional[ASTNode]:
        rule = self.grammar.get_rule(name)
        if not rule:
            return None
        return ASTNode(type=name, lang=self.grammar.lang_id)
