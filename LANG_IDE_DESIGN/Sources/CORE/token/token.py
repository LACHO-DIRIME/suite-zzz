"""
LANG_DESIGN_IDE — CORE/token/token.py
Base unit of the lexer. Phase 1 Step 1.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class TokenType(Enum):
    KEYWORD      = "KEYWORD"
    IDENTIFIER   = "IDENTIFIER"
    OPERATOR     = "OPERATOR"
    DELIMITER    = "DELIMITER"
    LITERAL_STR  = "LITERAL_STR"
    LITERAL_NUM  = "LITERAL_NUM"
    LITERAL_BOOL = "LITERAL_BOOL"
    COMMENT      = "COMMENT"
    WHITESPACE   = "WHITESPACE"
    NEWLINE      = "NEWLINE"
    EOF          = "EOF"
    UNKNOWN      = "UNKNOWN"
    CONV_DEF     = "CONV_DEF"    # ::=
    CONV_ARROW   = "CONV_ARROW"  # =>
    CONV_INTER   = "CONV_INTER"  # ∩
    CONV_EQUIV   = "CONV_EQUIV"  # ≡
    CONV_SYMBOL  = "CONV_SYMBOL" # #


class ParseError(Exception):
    def __init__(self, message: str, line: int = 0, col: int = 0,
                 token: Optional["Token"] = None,
                 rule: Optional[str] = None,
                 expected: Optional[str] = None):
        super().__init__(message)
        self.message = message
        self.line = line
        self.col = col
        self.token = token
        self.rule = rule
        self.expected = expected


@dataclass
class Token:
    type: TokenType
    value: str
    line: int
    col: int
    lang: str = "GENERIC"

    def to_dict(self) -> dict:
        return {"type": self.type.value, "value": self.value,
                "line": self.line, "col": self.col, "lang": self.lang}

    def is_keyword(self) -> bool:
        return self.type == TokenType.KEYWORD

    def is_conv(self) -> bool:
        return self.type.value.startswith("CONV_")


@dataclass
class TokenStream:
    tokens: list[Token] = field(default_factory=list)
    pos: int = 0

    def peek(self) -> Token:
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return Token(TokenType.EOF, "", -1, -1)

    def consume(self) -> Token:
        tok = self.peek()
        if self.pos < len(self.tokens):
            self.pos += 1
        return tok

    def expect(self, token_type: TokenType) -> Token:
        tok = self.peek()
        if tok.type != token_type:
            raise ParseError(
                f"Expected {token_type.value}, got {tok.type.value} '{tok.value}'",
                tok.line, tok.col, tok
            )
        return self.consume()

    def is_eof(self) -> bool:
        return self.pos >= len(self.tokens)

    def reset(self):
        self.pos = 0
