# TOOLS/validator — SPEC.md
# Step 5 of Phase 1
# Depends on: CORE/parser, CORE/grammar, CORE/lexer, CORE/token

## VALIDATOR — Full pipeline: text → result

### Interface

```python
class ValidationResult:
    valid: bool
    lang: str
    input_text: str
    token_count: int
    ast: ASTNode | None
    errors: list[str]
    warnings: list[str]
    rule_matched: str | None
    scalar_hint: float | None  # 0.0-1.0, quality estimate

    def summary() -> str       # one-line result string
    def to_dict() -> dict

class Validator:
    # Orchestrates: LexerEngine -> TokenStream -> Parser -> ParseResult -> ValidationResult

    def __init__(lang_id: str)
    def validate(text: str) -> ValidationResult
    def validate_file(path: str) -> list[ValidationResult]  # one per line/sentence
    def add_grammar(spec: GrammarSpec)
    def set_lang(lang_id: str)

def validate_lacho(text: str) -> ValidationResult:
    # Convenience function — uses 10197216LCH grammar and lexer
    # This is the primary entry point for 10197216LCH sentence validation

def validate_cookie_dog(text: str) -> ValidationResult:
    # Convenience function — uses 10197216CKKDG grammar
```

### Validation rules applied in order:

```
RULE_1: text is not empty
RULE_2: lexer produces no LexerError
RULE_3: token count >= 6 (10197216LCH sentences have 6 slots minimum)
RULE_4: first token is a valid LIBRARY keyword
RULE_5: BIND operator "=><="> is present
RULE_6: TERM "[...]" is present and not empty
RULE_7: KNOT "--[...]" is present
RULE_8: parser produces valid AST with no ParseError
RULE_9: scalar_hint computed from rule coverage (0 = all rules fail, 1 = all pass)
```

## Files to create:
- TOOLS/validator/validator.py       ← Validator, ValidationResult
- TOOLS/validator/rules.py           ← RULE_1 through RULE_9 as functions
- TOOLS/validator/__init__.py        ← exports: Validator, ValidationResult, validate_lacho
- TESTS/unit/test_validator.py       ← unit tests

## Test spec (test_validator.py):

```python
def test_validate_valid_lacho()
    # Full valid sentence returns ValidationResult(valid=True)

def test_validate_empty_input()
    # Empty string returns valid=False, error "empty input"

def test_validate_missing_library()
    # Sentence without TRUST/SAMU/etc first returns valid=False

def test_validate_missing_bind()
    # No =><=  returns valid=False

def test_validate_missing_term()
    # No [term] returns valid=False

def test_validate_scalar_hint_full()
    # All 9 rules pass -> scalar_hint == 1.0

def test_validate_scalar_hint_partial()
    # 5 of 9 rules pass -> scalar_hint ~= 0.55

def test_validate_file()
    # File with 3 sentences returns 3 ValidationResults

def test_validate_cookie_dog()
    # "POST /auth/cookie/login => { session_id }" returns valid=True
```
