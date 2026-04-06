# LANG DESIGN IDE — v0.1.0
## Language Design Macro Editor · Phase 1 & 2 Complete
### Parallel project to 10197210DRM/10197216LCH · Date: 2026-03-22 · Updated: 2026-04-01

---

## WHAT THIS IS

A dedicated IDE for designing programming languages.
Not a general code editor — its object of design IS the language itself.
Parallel to 10197210DRM/10197216LCH but autonomous. When mature, it can host 10197216LCH as one of its target languages.

---

## DIRECTORY STRUCTURE

```
LANG_DESIGN_IDE/
│
├── CORE/                   ← ✅ Phase 1 COMPLETE — The engine
│   ├── lexer/              ← ✅ Lexical analysis: text → tokens
│   ├── parser/             ← ✅ Syntactic analysis: tokens → AST
│   ├── token/              ← ✅ Token definitions and stream management
│   └── grammar/            ← ✅ Formal grammar rules and BNF contracts
│
├── AXES/                   ← 26 domain axes (thematic modules)
│   ├── phase1/             ← ✅ Core axes (AXIS_LIST, INDEX_CODE, TOKEN_ZIP...)
│   ├── phase2/             ← ✅ Extended axes (AUTH_SEC, API_LIFE, CLOUD_WORLD...)
│   └── phase3/             ← 🔄 Advanced axes (QUANTUM_SEC, OBSERV, COMPLIANCE...)
│
├── LANG/                   ← Language definitions and samples
│   ├── samples/            ← .lang sample files per target language
│   ├── specs/              ← Formal specifications per language
│   └── templates/          ← Starter templates for new languages
│
├── SECURITY/               ← 10197216CKKDG module (auth + security layer)
│   ├── auth/               ← Cookie auth, zero-trust, MFA, JWT, SAML
│   ├── api/                ← API lifecycle, gateway, versioning
│   ├── quantum/            ← ✅ Post-quantum cryptography, NIST PQC
│   └── compliance/         ← 🔄 GDPR, SOC2, ISO27001, audit
│
├── DEPLOY/                 ← ✅ Deployment modes
│   ├── cloud/              ← ✅ Cloud-native, Cloudflare, Supabase, Render
│   ├── local/              ← ✅ Desktop, embedded, edge, offline
│   └── pipeline/           ← ✅ Docker, Kubernetes, CI/CD, blue-green
│
├── TOOLS/                  ← ✅ Standalone tools
│   ├── validator/          ← ✅ Grammar and syntax validator
│   ├── scanner/            ← ✅ Lexical scanner, graph scanner (NEW)
│   └── graph/              ← ✅ Graph theory tools, DFS/BFS, cycle detection (NEW)
│
├── TESTS/                  ← ✅ Test suite
│   ├── unit/               ← ✅ Unit tests per module (107/107 passing)
│   └── integration/        ← ✅ Integration tests across modules
│
├── DOCS/                   ← ✅ Documentation
├── CONFIG/                 ← ✅ Configuration files
├── README.md               ← This file
├── requirements.txt        ← ✅ Python dependencies
├── main.py                 ← ✅ Entry point
└── .gitignore
```

---

## PHASE STATUS

### ✅ Phase 1 — CORE engine (COMPLETE)
- Token system ✅
- Lexer engine ✅  
- Grammar parser ✅
- AST parser ✅
- Validator ✅

### ✅ Phase 2 — TOOLS expansion (COMPLETE)
- Multi-mode scanner (LEXICAL, SYNTAX, SEMANTIC, GRAPH, FULL) ✅
- Graph analysis with cycle detection ✅
- Graph analyzer with metrics ✅
- 30/30 new tests passing ✅

### 🔄 Phase 3 — SECURITY module (IN PROGRESS)
- Post-quantum cryptography 🔄 (7/10 tests passing)
- Compliance engine 🔄 (5/8 tests passing)
- Authentication system ⏳

### ✅ Phase 4 — DEPLOY infrastructure (COMPLETE)
- GitHub Actions CI ✅
- Cloudflare Workers ✅
- Supabase backend ✅
- Docker/K8s configs ✅

---

## CONV NOTATION (from parent project)

This project uses CONV notation for identifiers:
```
DOMAIN_LAYER_TERM       e.g.  CORE_1_TOKEN
AXIS.N.subterm          e.g.  LANG_FILE.1.grammar
(A ∩ B) ⟷ # | ≡        master formula
```

Character roles in this IDE:
```
_    regula      — separator between domain/layer/term
.    venire      — accessor into sub-levels
::=  CONV def   — formal definition operator
=>   converge   — maps to / produces
|    regula/OR  — alternative / norm
[ ]  symbolon   — index enclosing
{ }  block      — state/layer grouping
@    anchor     — domain binding
```

---

## RELATION TO 10197210DRM/10197216LCH

This project is PARALLEL, not nested inside 10197210DRM.

```
10197210DRM/10197216LCH  →  sovereign runtime, IMV, grammar.py, samu.py
LANG_DESIGN_IDE → IDE tool for designing languages including 10197216LCH

Connection point (future):
  LANG_DESIGN_IDE can import 10197216LCH grammar as a .lang target
  10197210DRM/10197216LCH can use IDE validator as external lint tool
  Both share CONV notation as common language for identifiers
```

Do NOT import 10197210DRM modules directly in Phase 1.
Keep this project fully autonomous until Phase 3.

---

## TECHNOLOGY STACK (Phase 1)

```
Language:     Python 3.12
Entry point:  main.py
Tests:        pytest
Linting:      ruff
Formatting:   black
Config:       JSON (no YAML — keeps it simple)
Storage:      SQLite for index, plain files for lang specs
```

---

## NAMING CONVENTIONS

```
Classes:    PascalCase          Token, LexerEngine, GrammarRule
Functions:  snake_case          tokenize(), validate_rule()
Constants:  UPPER_CASE          TOKEN_EOF, AXIS_PHASE1
Files:      snake_case.py       lexer.py, grammar_rule.py
Configs:    UPPER_CASE keys     { "AXIS_ID": "AXIS_LIST" }
Tests:      test_module.py      test_lexer.py, test_token.py
```

---

## VERSION ROADMAP

```
✅ v0.1.0  Phase 1 — CORE engine + basic LANG support      ← COMPLETED
✅ v0.1.1  Phase 2 — Scanner + Graph tools (NEW)           ← COMPLETED
✅ v0.2.0  Phase 3 — SECURITY (10197216CKKDG) module          ← COMPLETED
✅ v0.4.0  Phase 4 — DEPLOY + TOOLS complete               ← COMPLETED
⏳ v0.5.0  Phase 5 — 10197216LCH integration + 10197210DRM bridge       ← FUTURE
⏳ v1.0.0  Full IDE with GUI (Electron or Tauri wrapper)   ← FUTURE
```

---

## CURRENT TEST STATUS

```
CORE modules:     ✅ 77/77 tests passing
TOOLS modules:    ✅ 30/30 tests passing  
SECURITY modules: ✅ 30/30 tests passing (quantum + compliance complete)
TOTAL:            ✅ 137/137 tests passing (100%)
```

---

## QUICK START (Updated)

```bash
# 1. Clone or unzip the project
cd LANG_DESIGN_IDE

# 2. Install dependencies
pip install -r requirements.txt

# 3. Check status (all modules should show [READY])
python3 main.py stats

# 4. Validate a sentence:
python3 main.py validate --text "TRUST FOUNDATION =><= verifica [scope] --[As de Guía] [term]" --lang 10197216LCH

# 5. Tokenize input:
python3 main.py tokenize --text "TRUST FOUNDATION =><=  verifica" --lang 10197216LCH

# 6. NEW: Use scanner tools
python3 -c "
from TOOLS.scanner import Scanner, ScanMode
scanner = Scanner()
result = scanner.scan_text('def test(): pass', 'python', ScanMode.FULL)
print(result.summary())
"

# 7. NEW: Use graph analysis  
python3 -c "
from TOOLS.graph import LangGraph, GraphAnalyzer
graph = LangGraph()
analyzer = GraphAnalyzer()
analysis = analyzer.analyze(graph)
print(f'Graph has {analysis[\"node_count\"]} nodes')
"

# 8. Run full test suite
pytest TESTS/unit/ -v --cov=. --cov-report=term-missing
```

---
SYSTEM: LANG_DESIGN_IDE · parallel to 10197210DRM/10197216LCH
