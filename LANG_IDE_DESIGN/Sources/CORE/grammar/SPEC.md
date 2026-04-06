# CORE/grammar — SPEC.md
# Step 3 of Phase 1
# Depends on: CORE/token/token.py

## GRAMMAR — Formal rules for a language

### Interface

```python
class GrammarRule:
    name: str              # rule name e.g. "SENTENCE", "LIBRARY"
    pattern: list[str]     # ordered list of expected token types/values
    optional: list[str]    # optional elements
    repeatable: bool       # can this rule repeat?
    description: str       # human-readable explanation

class GrammarSpec:
    lang_id: str           # e.g. "10197216LCH"
    version: str           # e.g. "1.0"
    rules: list[GrammarRule]
    start_rule: str        # entry point rule name
    keywords: list[str]    # reserved words for this language
    operators: list[str]   # valid operators
    delimiters: list[str]  # valid delimiters

    def get_rule(name: str) -> GrammarRule | None
    def add_rule(rule: GrammarRule)
    def to_bnf() -> str            # export as BNF string
    def to_dict() -> dict          # export as JSON-serializable dict

class GrammarLoader:
    def load_from_json(path: str) -> GrammarSpec
    def load_from_bnf(path: str) -> GrammarSpec
    def save_to_json(spec: GrammarSpec, path: str)
```

### Built-in grammars

```python
def make_lacho_grammar() -> GrammarSpec:
    # 10197216LCH canonical sentence:
    # SENTENCE ::= LIBRARY SUBJECT BIND VERB OBJECT KNOT TERM
    # LIBRARY  ::= "TRUST" | "SAMU" | "CRYPTO" | "GATE"
    #            | "STACKING" | "WORK" | "SOCIAL" | "METHOD" | "ACTIVITY"
    # BIND     ::= "=><=">
    # KNOT     ::= "--[" KNOT_TYPE "]"
    # KNOT_TYPE::= "As de Guía" | "Ballestrinque" | "⊗" | "Corredizo"
    # TERM     ::= "[" IDENTIFIER "]"
    # ABORT    ::= "!!" "Abort" "!!" ("--" "--" IDENTIFIER)?

def make_cookie_dog_grammar() -> GrammarSpec:
    # 10197216CKKDG.SOFT protocol sentences
    # AUTH_STMT  ::= METHOD PATH "=>" RESPONSE_TYPE
    # ZERO_TRUST ::= "NEVER_TRUST" ∩ "ALWAYS_VERIFY" ∩ "LEAST_PRIVILEGE"
    # COOKIE     ::= "generate" "(" SESSION_ID ")" "->" COOKIE_FLAGS
```

## Files to create:
- CORE/grammar/grammar.py      ← GrammarRule, GrammarSpec, GrammarLoader
- CORE/grammar/builtins.py     ← make_lacho_grammar, make_cookie_dog_grammar
- CORE/grammar/__init__.py     ← exports: GrammarSpec, GrammarRule, GrammarLoader
- LANG/specs/lacho_spec.json   ← 10197216LCH grammar as JSON
- LANG/specs/cookie_dog_spec.json ← 10197216CKKDG grammar as JSON
- TESTS/unit/test_grammar.py   ← unit tests

## 10197216LCH grammar JSON format (lacho_spec.json):

```json
{
  "lang_id": "10197216LCH",
  "version": "1.0",
  "start_rule": "SENTENCE",
  "keywords": [
    "TRUST", "SAMU", "CRYPTO", "GATE",
    "STACKING", "WORK", "SOCIAL", "METHOD", "ACTIVITY",
    "COGNITIVO", "THEATER", "RUNNER", "10197216KLL"
  ],
  "operators": ["=><=" , "=>", "<=", "--[", "!!", "∩", "≡", "::=", "⟷"],
  "delimiters": ["[", "]", "(", ")", "{", "}", "/*", "*/", "//"],
  "rules": [
    {
      "name": "SENTENCE",
      "pattern": ["LIBRARY", "SUBJECT", "BIND", "VERB", "OBJECT", "KNOT", "TERM"],
      "optional": [],
      "repeatable": false,
      "description": "Canonical 10197216LCH sentence — 6 mandatory slots"
    },
    {
      "name": "LIBRARY",
      "pattern": ["KEYWORD"],
      "optional": [],
      "repeatable": false,
      "description": "One of the 9 sovereign libraries"
    },
    {
      "name": "BIND",
      "pattern": ["=><=" ],
      "optional": [],
      "repeatable": false,
      "description": "Sovereign binding operator"
    },
    {
      "name": "KNOT",
      "pattern": ["--[", "KNOT_TYPE", "]"],
      "optional": [],
      "repeatable": false,
      "description": "Knot type: As de Guía | Ballestrinque | ⊗ | Corredizo"
    },
    {
      "name": "TERM",
      "pattern": ["[", "IDENTIFIER", "]"],
      "optional": [],
      "repeatable": false,
      "description": "Active sovereign term — required for sentence to execute"
    },
    {
      "name": "ABORT",
      "pattern": ["!!", "Abort", "!!"],
      "optional": ["--", "--", "IDENTIFIER"],
      "repeatable": false,
      "description": "Abort gate — halts execution with optional error code"
    }
  ]
}
```

## Test spec (test_grammar.py):

```python
def test_grammar_spec_creation()       # GrammarSpec with lang_id and rules
def test_get_rule_exists()             # get_rule("SENTENCE") returns GrammarRule
def test_get_rule_missing()            # get_rule("NONEXISTENT") returns None
def test_add_rule()                    # add_rule() appends to rules list
def test_to_bnf_lacho()                # to_bnf() includes SENTENCE definition
def test_to_dict_serializable()        # to_dict() returns JSON-serializable dict
def test_load_from_json()              # loads lacho_spec.json correctly
def test_save_to_json()                # saves and reloads with same content
def test_make_lacho_grammar()          # factory has SENTENCE as start_rule
def test_lacho_grammar_keywords()      # TRUST in keywords list
```
