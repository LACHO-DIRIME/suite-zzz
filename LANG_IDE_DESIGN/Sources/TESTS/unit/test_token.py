"""test_token.py — LANG_DESIGN_IDE Phase 1 Gate tests."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
import pytest
from CORE.token.token import Token, TokenType, TokenStream, ParseError

def test_token_creation():
    t = Token(TokenType.KEYWORD, "TRUST", 1, 0, "10197216LCH")
    assert t.type == TokenType.KEYWORD and t.value == "TRUST"

def test_token_is_keyword():
    assert Token(TokenType.KEYWORD, "TRUST", 1, 0).is_keyword()
    assert not Token(TokenType.IDENTIFIER, "foo", 1, 0).is_keyword()

def test_token_is_conv():
    assert Token(TokenType.CONV_DEF, "::=", 1, 0).is_conv()
    assert not Token(TokenType.KEYWORD, "TRUST", 1, 0).is_conv()

def test_token_to_dict():
    d = Token(TokenType.KEYWORD, "TRUST", 1, 5, "10197216LCH").to_dict()
    assert d["type"] == "KEYWORD" and d["value"] == "TRUST" and d["line"] == 1

def test_stream_peek_no_advance():
    s = TokenStream([Token(TokenType.KEYWORD, "A", 1, 0)])
    s.peek(); s.peek()
    assert s.pos == 0

def test_stream_consume_advance():
    s = TokenStream([Token(TokenType.KEYWORD, "A", 1, 0),
                     Token(TokenType.IDENTIFIER, "B", 1, 2)])
    s.consume()
    assert s.pos == 1

def test_stream_expect_match():
    s = TokenStream([Token(TokenType.KEYWORD, "TRUST", 1, 0)])
    t = s.expect(TokenType.KEYWORD)
    assert t.value == "TRUST"

def test_stream_expect_fail():
    s = TokenStream([Token(TokenType.IDENTIFIER, "foo", 1, 0)])
    with pytest.raises(ParseError):
        s.expect(TokenType.KEYWORD)

def test_stream_eof():
    s = TokenStream([Token(TokenType.EOF, "", 1, 0)])
    s.consume()
    assert s.is_eof()

def test_parse_error_fields():
    e = ParseError("test error", 3, 5)
    assert e.line == 3 and e.col == 5
