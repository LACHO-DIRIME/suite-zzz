# CORE/token — SPEC.md
# Step 1 of Phase 1
# Your AI IDE should implement token.py based on this spec exactly.

## TOKEN — Base unit of the lexer

### Interface

```python
class TokenType(Enum):
    # Structural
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
    # CONV-specific
    CONV_DEF     = "CONV_DEF"      # ::=
    CONV_ARROW   = "CONV_ARROW"    # =>
    CONV_INTER   = "CONV_INTER"    # ∩
    CONV_EQUIV   = "CONV_EQUIV"    # ≡
    CONV_SYMBOL  = "CONV_SYMBOL"   # # used as symbolon

class Token:
    type: TokenType
    value: str
    line: int
    col: int
    lang: str              # which language this token belongs to

    def to_dict(self) -> dict
    def is_keyword(self) -> bool
    def is_conv(self) -> bool   # True if type starts with CONV_
```

### TokenStream

```python
class TokenStream:
    tokens: list[Token]
    pos: int

    def peek() -> Token          # read without consuming
    def consume() -> Token       # read and advance
    def expect(type) -> Token    # consume or raise ParseError
    def is_eof() -> bool
    def reset()
```

### ParseError

```python
class ParseError(Exception):
    message: str
    line: int
    col: int
    token: Token | None
```

## Files to create:
- CORE/token/token.py        ← Token, TokenType, TokenStream, ParseError
- CORE/token/__init__.py     ← exports: Token, TokenType, TokenStream, ParseError
- TESTS/unit/test_token.py   ← unit tests (see test spec below)

## Test spec (test_token.py):

```python
def test_token_creation()         # Token(KEYWORD, "if", 1, 1, "10197216LCH")
def test_token_is_keyword()       # token.is_keyword() returns True for KEYWORD type
def test_token_is_conv()          # token.is_conv() returns True for CONV_DEF type
def test_token_to_dict()          # returns dict with all fields
def test_stream_peek_no_advance() # peek() does not move pos
def test_stream_consume_advance() # consume() moves pos forward
def test_stream_expect_match()    # expect(KEYWORD) on KEYWORD token returns it
def test_stream_expect_fail()     # expect(KEYWORD) on IDENTIFIER raises ParseError
def test_stream_eof()             # is_eof() True when pos >= len(tokens)
def test_parse_error_fields()     # ParseError has message, line, col
```
