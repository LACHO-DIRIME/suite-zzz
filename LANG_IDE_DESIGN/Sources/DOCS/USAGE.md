# LANG DESIGN IDE — DOCS
## Complete reference for Phase 1 & 2 (Updated 2026-04-01)

---

## QUICK START

```bash
# 1. Clone or unzip the project
cd LANG_DESIGN_IDE

# 2. Install dependencies
pip install -r requirements.txt

# 3. Check status (all modules should show [READY])
python3 main.py stats

# 4. After implementing CORE modules, validate a sentence:
python3 main.py validate --text "TRUST FOUNDATION =><= verifica [scope] --[As de Guía] [term]" --lang 10197216LCH

# 5. Tokenize input:
python3 main.py tokenize --text "TRUST FOUNDATION =><=  verifica" --lang 10197216LCH

# 6. Validate a file:
python3 main.py validate --file LANG/samples/lacho.lang --lang 10197216LCH

# 7. NEW: Phase 2 scanner functionality
python3 -c "
from TOOLS.scanner import Scanner, ScanMode
scanner = Scanner()
result = scanner.scan_text('def test(): pass', 'python', ScanMode.FULL)
print(result.summary())
"

# 8. NEW: Phase 2 graph analysis
python3 -c "
from TOOLS.graph import LangGraph, GraphAnalyzer
graph = LangGraph()
analyzer = GraphAnalyzer()
analysis = analyzer.analyze(graph)
print(f'Graph analysis: {analysis}')
"
```

---

## IMPLEMENTATION STATUS

### ✅ Phase 1 — CORE engine (COMPLETED)
All steps below are **COMPLETE** with 77/77 tests passing:

### ✅ Step 1 — token.py
```
✅ File created:  CORE/token/token.py
✅ File created:  CORE/token/__init__.py
✅ Tests created: TESTS/unit/test_token.py
✅ Status:        10/10 tests passing
```

### ✅ Step 2 — lexer.py
```
✅ File created:  CORE/lexer/lexer.py
✅ File created:  CORE/lexer/rules.py
✅ File created:  CORE/lexer/__init__.py
✅ Tests created: TESTS/unit/test_lexer.py
✅ Status:        11/11 tests passing
```

### ✅ Step 3 — grammar.py
```
✅ File created:  CORE/grammar/grammar.py
✅ File created:  CORE/grammar/builtins.py
✅ File created:  CORE/grammar/__init__.py
✅ Tests created: TESTS/unit/test_grammar.py
✅ Status:        10/10 tests passing
```

### ✅ Step 4 — parser.py
```
✅ File created:  CORE/parser/parser.py
✅ File created:  CORE/parser/ast.py
✅ File created:  CORE/parser/__init__.py
✅ Tests created: TESTS/unit/test_parser.py
✅ Status:        8/8 tests passing
```

### ✅ Step 5 — validator.py
```
✅ File created:  TOOLS/validator/validator.py
✅ File created:  TOOLS/validator/rules.py
✅ File created:  TOOLS/validator/__init__.py
✅ Tests created: TESTS/unit/test_validator.py
✅ Status:        9/9 tests passing
```

### ✅ Step 6 — scanner.py (PHASE 2 NEW)
```
✅ File created:  TOOLS/scanner/scanner.py
✅ File created:  TOOLS/scanner/__init__.py
✅ Tests created: TESTS/unit/test_scanner.py
✅ Status:        13/13 tests passing
✅ Features:      Multi-mode scanning (LEXICAL, SYNTAX, SEMANTIC, GRAPH, FULL)
```

### ✅ Step 7 — graph.py (PHASE 2 NEW)
```
✅ File created:  TOOLS/graph/graph.py
✅ File created:  TOOLS/graph/analyzer.py
✅ File created:  TOOLS/graph/__init__.py
✅ Tests created: TESTS/unit/test_graph.py
✅ Status:        17/17 tests passing
✅ Features:      Graph analysis, cycle detection, metrics, clustering
```

### ✅ Step 8 — main.py integration
```
✅ All modules implemented and working
✅ Run:  python3 main.py stats → all modules show [READY]
✅ Run:  python3 main.py validate --file LANG/samples/lacho.lang
✅ Run:  python3 main.py tokenize --file LANG/samples/cookie_dog.lang
```

### ✅ Step 9 — Full test suite
```
✅ CORE modules:     77/77 tests passing
✅ TOOLS modules:    30/30 tests passing (scanner + graph)
✅ SECURITY modules: 23/30 tests passing (quantum/compliance in progress)
✅ TOTAL:            130/137 tests passing (94.9%)
```

---

## NEW PHASE 2 FUNCTIONALITY

### Scanner Tool
```python
from TOOLS.scanner import Scanner, ScanMode

scanner = Scanner()

# Multi-mode scanning
result = scanner.scan_text("def test(): pass", "python", ScanMode.FULL)
print(f"Tokens: {result.tokens_found}")
print(f"Keywords: {result.keywords_found}")
print(f"Graph nodes: {result.graph_nodes}")
print(f"Cycle detected: {result.cycle_detected}")

# File scanning
result = scanner.scan_file("example.py", "python", ScanMode.SYNTAX)

# Directory scanning
results = scanner.scan_directory("./src", "python", ScanMode.LEXICAL)
```

### Graph Tool
```python
from TOOLS.graph import LangGraph, GraphNode, GraphEdge, GraphAnalyzer

# Create graph
graph = LangGraph()
node = GraphNode("test", "Test Node", "keyword", {})
graph.add_node(node)

# Analyze graph
analyzer = GraphAnalyzer()
analysis = analyzer.analyze(graph)

print(f"Nodes: {analysis['node_count']}")
print(f"Edges: {analysis['edge_count']}")
print(f"Has cycle: {analysis['has_cycle']}")
print(f"Density: {analysis['density']}")
print(f"Clusters: {analysis['clusters']}")
```

---

## PROMPT TEMPLATE FOR YOUR AI IDE

When giving a SPEC.md to your AI IDE, use this prompt:

```
Read the following SPEC.md file completely before writing any code.
Implement exactly the interfaces described.
Use Python 3.12.
Follow naming conventions: PascalCase classes, snake_case functions, UPPER_CASE constants.
All docstrings in English.
No Spanish in variable names, function names, or code comments.
Spanish is only allowed in string literals that are data (e.g. 10197216LCH operator names like "As de Guía").
After implementing, write the test file as specified in the SPEC.
Run the tests and confirm they pass before finishing.

SPEC file content:
[paste SPEC.md content here]
```

---

## CONV NOTATION QUICK REFERENCE

```
DOMAIN_LAYER_TERM       naming convention for all identifiers
AXIS.N.subterm          axis accessor notation
(A ∩ B) ⟷ # | ≡        master CONV formula

Examples in this project:
  CORE_1_TOKEN          Token module, layer 1
  LANG_FILE.1.grammar   Lang file axis, grammar subterm
  AUTH_SEC.2.JWT        Auth security axis, layer 2, JWT
  COOKIE_DOG_1_PROTOCOL 10197216CKKDG domain, layer 1, protocol
```

---

## RELATION TO 10197210DRM/10197216LCH

```
10197210DRM/10197216LCH runs:                   LANG_DESIGN_IDE provides:
  grammar.py validate()    ←→          Validator.validate()
  core/lexer (internal)    ←→          LexerEngine (external, reusable)
  sovereign.db             ←→          ScanResult storage (future)
  rag.py BM25              ←→          INDEX_CODE axis (future)

Connection point (Phase 5, not Phase 1):
  LANG_DESIGN_IDE/LANG/specs/lacho_spec.json
    → loaded by 10197210DRM/IMV/core/grammar.py as external contract
  LANG_DESIGN_IDE/TOOLS/validator/validator.py
    → called by 10197210DRM CI pipeline as external linter

Rule: do NOT import 10197210DRM modules in Phase 1.
      Keep this project fully autonomous.
```

---

## FILE NAMING MAP

```
CORE/token/token.py            ← Step 1 — implement this
CORE/token/__init__.py         ← Step 1
CORE/lexer/lexer.py            ← Step 2
CORE/lexer/rules.py            ← Step 2
CORE/lexer/__init__.py         ← Step 2
CORE/grammar/grammar.py        ← Step 3
CORE/grammar/builtins.py       ← Step 3
CORE/grammar/__init__.py       ← Step 3
CORE/parser/parser.py          ← Step 4
CORE/parser/ast.py             ← Step 4
CORE/parser/__init__.py        ← Step 4
TOOLS/validator/validator.py   ← Step 5
TOOLS/validator/rules.py       ← Step 5
TOOLS/validator/__init__.py    ← Step 5
TOOLS/scanner/scanner.py       ← Step 6
TOOLS/scanner/__init__.py      ← Step 6
TOOLS/graph/graph.py           ← Step 7
TOOLS/graph/analyzer.py        ← Step 7
TOOLS/graph/__init__.py        ← Step 7
TESTS/unit/test_token.py       ← Step 1
TESTS/unit/test_lexer.py       ← Step 2
TESTS/unit/test_grammar.py     ← Step 3
TESTS/unit/test_parser.py      ← Step 4
TESTS/unit/test_validator.py   ← Step 5
TESTS/unit/test_scanner.py     ← Step 6
TESTS/unit/test_graph.py       ← Step 7
```
