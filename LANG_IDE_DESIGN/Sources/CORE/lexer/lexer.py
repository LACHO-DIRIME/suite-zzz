"""
LANG_DESIGN_IDE — CORE/lexer/lexer.py
Text → TokenStream. Phase 1 Step 2.
"""
from __future__ import annotations
import re
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from dataclasses import dataclass, field
from CORE.token.token import Token, TokenType, TokenStream


class LexerError(Exception):
    def __init__(self, message: str, line: int = 0, col: int = 0, char: str = ""):
        super().__init__(message)
        self.message = message; self.line = line; self.col = col; self.char = char


@dataclass
class LexerRule:
    pattern: str
    token_type: TokenType
    priority: int = 0


@dataclass
class LexerConfig:
    lang_id: str
    rules: list[LexerRule] = field(default_factory=list)
    skip_whitespace: bool = True
    skip_comments: bool = False
    case_sensitive: bool = True


class LexerEngine:
    def __init__(self, config: LexerConfig):
        self.config = config
        self._compiled: list[tuple[re.Pattern, LexerRule]] = []
        self._compile_rules()

    def _compile_rules(self):
        rules = sorted(self.config.rules, key=lambda r: -r.priority)
        flags = 0 if self.config.case_sensitive else re.IGNORECASE
        self._compiled = [(re.compile(r.pattern, flags), r) for r in rules]

    def add_rule(self, rule: LexerRule):
        self.config.rules.append(rule)
        self._compile_rules()

    def reset(self):
        self._compile_rules()

    def tokenize_line(self, line: str, line_num: int) -> list[Token]:
        tokens = []
        col = 0
        while col < len(line):
            matched = False
            for pattern, rule in self._compiled:
                m = pattern.match(line, col)
                if m:
                    value = m.group(0)
                    tok_type = rule.token_type
                    if tok_type == TokenType.WHITESPACE and self.config.skip_whitespace:
                        col = m.end(); matched = True; break
                    if tok_type == TokenType.COMMENT and self.config.skip_comments:
                        col = m.end(); matched = True; break
                    tokens.append(Token(tok_type, value, line_num, col, self.config.lang_id))
                    col = m.end(); matched = True; break
            if not matched:
                raise LexerError(f"Unknown character '{line[col]}'", line_num, col, line[col])
        return tokens

    def tokenize(self, text: str) -> TokenStream:
        tokens = []
        for i, line in enumerate(text.splitlines(), 1):
            tokens.extend(self.tokenize_line(line, i))
            tokens.append(Token(TokenType.NEWLINE, "\n", i, len(line), self.config.lang_id))
        tokens.append(Token(TokenType.EOF, "", len(text.splitlines()) + 1, 0, self.config.lang_id))
        return TokenStream(tokens=tokens)
