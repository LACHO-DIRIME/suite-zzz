# CORE/lexer — SPEC.md
# Step 2 of Phase 1
# Depends on: CORE/token/token.py

## LEXER — Text to TokenStream

### Interface

```python
class LexerRule:
    pattern: str           # regex string
    token_type: TokenType
    priority: int          # higher = checked first

class LexerConfig:
    lang_id: str           # e.g. "10197216LCH", "C", "10197216CKKDG"
    rules: list[LexerRule]
    skip_whitespace: bool  # default True
    skip_comments: bool    # default False
    case_sensitive: bool   # default True

class LexerEngine:
    config: LexerConfig

    def tokenize(text: str) -> TokenStream
    def tokenize_line(line: str, line_num: int) -> list[Token]
    def add_rule(rule: LexerRule)
    def reset()
```

### Built-in rule sets (factory functions)

```python
def make_lacho_lexer() -> LexerEngine
    # Rules for 10197216LCH language:
    # Keywords: TRUST SAMU CRYPTO GATE STACKING WORK SOCIAL METHOD ACTIVITY
    # Operators: =><=  =>  <=  --[  ]  !!  @  [  ]
    # CONV symbols: ::=  ∩  ≡  ⟷  ⟲  ⊢
    # Identifiers: [A-Z][A-Z0-9_]*  (UPPER_CASE only in 10197216LCH)
    # String literals: "..." and [...]
    # Comments: /* ... */ and // ...

def make_c_lexer() -> LexerEngine
    # Standard C lexer rules

def make_generic_lexer() -> LexerEngine
    # Minimal lexer — works for any language as baseline
```

### LexerError

```python
class LexerError(Exception):
    message: str
    line: int
    col: int
    char: str              # the character that caused the error
```

## Files to create:
- CORE/lexer/lexer.py         ← LexerRule, LexerConfig, LexerEngine, LexerError
- CORE/lexer/rules.py         ← make_lacho_lexer, make_c_lexer, make_generic_lexer
- CORE/lexer/__init__.py      ← exports: LexerEngine, LexerConfig, LexerRule
- TESTS/unit/test_lexer.py    ← unit tests

## Test spec (test_lexer.py):

```python
def test_tokenize_simple_keyword()    # "TRUST" -> Token(KEYWORD, "TRUST")
def test_tokenize_conv_arrow()        # "=>" -> Token(CONV_ARROW, "=>")
def test_tokenize_conv_def()          # "::=" -> Token(CONV_DEF, "::=")
def test_tokenize_identifier()        # "FOUNDATION" -> Token(IDENTIFIER, ...)
def test_tokenize_string_literal()    # '"hello"' -> Token(LITERAL_STR, "hello")
def test_tokenize_number()            # "42" -> Token(LITERAL_NUM, "42")
def test_tokenize_comment_skip()      # "// comment" skipped when skip_comments=True
def test_tokenize_multiline()         # counts line numbers correctly
def test_lexer_unknown_char()         # raises LexerError for unknown char
def test_make_lacho_lexer()           # factory returns LexerEngine with 10197216LCH rules
def test_make_generic_lexer()         # factory returns baseline LexerEngine
```
