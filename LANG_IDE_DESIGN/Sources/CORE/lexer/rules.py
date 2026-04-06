"""
LANG_DESIGN_IDE — CORE/lexer/rules.py
Built-in lexer factories. Phase 1 Step 2.
"""
from __future__ import annotations
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from CORE.token.token import TokenType
from CORE.lexer.lexer import LexerRule, LexerConfig, LexerEngine

LACHO_KEYWORDS = [
    "TRUST","SAMU","CRYPTO","GATE","STACKING",
    "WORK","SOCIAL","METHOD","ACTIVITY","COGNITIVO",
    "THEATER","RUNNER","10197216KLL","10197216LPSR"
]


def make_lacho_lexer() -> LexerEngine:
    kw_pattern = r"\b(" + "|".join(LACHO_KEYWORDS) + r")\b"
    rules = [
        LexerRule(r"/\*.*?\*/",    TokenType.COMMENT,     90),
        LexerRule(r"//[^\n]*",     TokenType.COMMENT,     90),
        LexerRule(r"::=",          TokenType.CONV_DEF,    85),
        LexerRule(r"=><=",         TokenType.OPERATOR,    84),
        LexerRule(r"=>",           TokenType.CONV_ARROW,  83),
        LexerRule(r"--\[",         TokenType.OPERATOR,    82),
        LexerRule(r"!!",           TokenType.OPERATOR,    81),
        LexerRule(r"∩",            TokenType.CONV_INTER,  80),
        LexerRule(r"≡",            TokenType.CONV_EQUIV,  80),
        LexerRule(r"⟷|⟲|⊢",       TokenType.CONV_SYMBOL, 79),
        LexerRule(kw_pattern,      TokenType.KEYWORD,     70),
        LexerRule(r'"[^"]*"',      TokenType.LITERAL_STR, 65),
        LexerRule(r"\[[^\]]*\]",   TokenType.DELIMITER,   64),
        LexerRule(r"[{(}\)]",      TokenType.DELIMITER,   63),
        LexerRule(r"@[A-Za-z_]\w*",TokenType.IDENTIFIER,  62),
        LexerRule(r"#[A-Za-z_]\w*",TokenType.CONV_SYMBOL, 62),
        LexerRule(r"\$[a-z]{3}\b", TokenType.IDENTIFIER,  61),
        LexerRule(r"[A-Za-z_][\w\-\.]*", TokenType.IDENTIFIER, 50),
        LexerRule(r"\d+(\.\d+)?",  TokenType.LITERAL_NUM, 45),
        LexerRule(r"[=<>!|&]+",    TokenType.OPERATOR,    40),
        LexerRule(r"[ \t]+",       TokenType.WHITESPACE,  10),
        LexerRule(r"[\[\]]",          TokenType.DELIMITER,   9),
    ]
    cfg = LexerConfig(lang_id="10197216LCH", rules=rules,
                      skip_whitespace=True, skip_comments=False, case_sensitive=True)
    return LexerEngine(cfg)


def make_generic_lexer() -> LexerEngine:
    rules = [
        LexerRule(r"[A-Za-z_]\w*", TokenType.IDENTIFIER,  50),
        LexerRule(r"\d+",          TokenType.LITERAL_NUM,  45),
        LexerRule(r'"[^"]*"',      TokenType.LITERAL_STR,  44),
        LexerRule(r"[=<>!|&+\-*/]",TokenType.OPERATOR,     40),
        LexerRule(r"[(){}\[\];,]", TokenType.DELIMITER,    38),
        LexerRule(r"[ \t\r]+",     TokenType.WHITESPACE,   10),
    ]
    cfg = LexerConfig(lang_id="GENERIC", rules=rules)
    return LexerEngine(cfg)


def make_c_lexer() -> LexerEngine:
    c_kw = r"\b(int|char|float|double|void|if|else|for|while|return|struct|typedef)\b"
    rules = [
        LexerRule(r"/\*.*?\*/",  TokenType.COMMENT,     90),
        LexerRule(r"//[^\n]*",   TokenType.COMMENT,     90),
        LexerRule(c_kw,          TokenType.KEYWORD,     70),
        LexerRule(r'"[^"]*"',    TokenType.LITERAL_STR, 65),
        LexerRule(r"'[^']*'",    TokenType.LITERAL_STR, 65),
        LexerRule(r"\d+",        TokenType.LITERAL_NUM,  45),
        LexerRule(r"[A-Za-z_]\w*",TokenType.IDENTIFIER, 50),
        LexerRule(r"[=<>!|&+\-*/;,]",TokenType.OPERATOR,40),
        LexerRule(r"[(){}\[\]]", TokenType.DELIMITER,   38),
        LexerRule(r"[ \t\r]+",   TokenType.WHITESPACE,  10),
    ]
    cfg = LexerConfig(lang_id="C", rules=rules, skip_comments=True)
    return LexerEngine(cfg)
