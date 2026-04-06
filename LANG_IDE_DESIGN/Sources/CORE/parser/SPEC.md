# CORE/parser — SPEC.md
# Step 4 of Phase 1
# Depends on: CORE/token, CORE/grammar, CORE/lexer

## PARSER — TokenStream to AST

### Interface

```python
class ASTNode:
    type: str              # rule name e.g. "SENTENCE", "LIBRARY", "TERM"
    value: str | None      # literal value if leaf node
    children: list[ASTNode]
    line: int
    col: int
    lang: str

    def is_leaf() -> bool
    def to_dict() -> dict
    def pretty_print(indent: int = 0) -> str

class ParseResult:
    success: bool
    ast: ASTNode | None
    errors: list[ParseError]
    warnings: list[str]
    lang: str
    rule_used: str         # which top-level rule matched

class Parser:
    grammar: GrammarSpec

    def parse(stream: TokenStream) -> ParseResult
    def parse_rule(name: str, stream: TokenStream) -> ASTNode | None
    def reset()
```

### ParseError (extended from token.py)

```python
class ParseError(Exception):
    message: str
    line: int
    col: int
    token: Token | None
    rule: str | None       # which rule was being parsed
    expected: str | None   # what was expected
```

## Files to create:
- CORE/parser/parser.py      ← ASTNode, ParseResult, Parser
- CORE/parser/ast.py         ← ASTNode tree utilities (walk, search, transform)
- CORE/parser/__init__.py    ← exports: Parser, ParseResult, ASTNode
- TESTS/unit/test_parser.py  ← unit tests

## Test spec (test_parser.py):

```python
def test_parse_valid_lacho_sentence()
    # Input: "TRUST FOUNDATION =><= verifica [scope] --[As de Guía] [term]"
    # Result: ParseResult(success=True, ast=ASTNode(type="SENTENCE"))

def test_parse_invalid_missing_term()
    # Input: "TRUST FOUNDATION =><= verifica [scope] --[As de Guía]"
    # Result: ParseResult(success=False, errors=[ParseError(...)])

def test_parse_abort_sentence()
    # Input: "!! Abort !! -- -- H06"
    # Result: ParseResult(success=True, ast=ASTNode(type="ABORT"))

def test_ast_node_is_leaf()
    # Leaf node has no children

def test_ast_node_to_dict()
    # to_dict() is JSON-serializable

def test_ast_pretty_print()
    # Returns indented string representation

def test_parse_result_has_errors()
    # ParseResult.errors populated on failure

def test_parser_reset()
    # parser.reset() clears internal state
```
