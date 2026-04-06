"""test_lexer.py — lexer unit tests."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
import pytest
from CORE.lexer.lexer import LexerError
from CORE.lexer.rules import make_lacho_lexer, make_generic_lexer
from CORE.token.token import TokenType

def _types(text):
    return [(t.type, t.value) for t in make_lacho_lexer().tokenize(text).tokens
            if t.type not in (TokenType.NEWLINE, TokenType.EOF, TokenType.WHITESPACE)]

def test_tokenize_simple_keyword():
    toks = _types("TRUST")
    assert toks[0] == (TokenType.KEYWORD, "TRUST")

def test_tokenize_conv_arrow():
    toks = _types("=>")
    assert any(t[0] == TokenType.CONV_ARROW for t in toks)

def test_tokenize_conv_def():
    toks = _types("::=")
    assert any(t[0] == TokenType.CONV_DEF for t in toks)

def test_tokenize_identifier():
    toks = _types("FOUNDATION")
    assert toks[0][0] == TokenType.IDENTIFIER

def test_tokenize_string_literal():
    toks = _types('"hello"')
    assert toks[0][0] == TokenType.LITERAL_STR

def test_tokenize_number():
    toks = _types("42")
    assert toks[0] == (TokenType.LITERAL_NUM, "42")

def test_tokenize_comment_skip():
    lex = make_lacho_lexer()
    lex.config.skip_comments = True
    stream = lex.tokenize("// this is a comment\nTRUST")
    types = [t.type for t in stream.tokens
             if t.type not in (TokenType.NEWLINE, TokenType.EOF, TokenType.WHITESPACE)]
    assert TokenType.COMMENT not in types

def test_tokenize_multiline():
    stream = make_lacho_lexer().tokenize("TRUST\nSAMU")
    lines = [t.line for t in stream.tokens if t.value in ("TRUST", "SAMU")]
    assert lines == [1, 2]

def test_lexer_unknown_char():
    with pytest.raises(LexerError):
        make_lacho_lexer().tokenize("TRUST \x00 FOUNDATION")

def test_make_lacho_lexer():
    lex = make_lacho_lexer()
    assert lex.config.lang_id == "10197216LCH"

def test_make_generic_lexer():
    lex = make_generic_lexer()
    assert lex.config.lang_id == "GENERIC"
