## [Phase 2 Scanner+Graph] — 2026-04-02
### Added
- Scanner LEXICAL/SYNTAX/SEMANTIC/GRAPH/FULL modes verified
- LangGraph add_node/add_edge/analyze/has_cycle verified  
- GraphNode, GraphEdge, GraphAnalyzer verified
- conftest.py raíz para PYTHONPATH automático
- test_scan_lacho_corpus_lexical contra corpus real
### Fixed
- __init__.py en TOOLS/scanner/ y TOOLS/graph/ 
- sys.path en tests para importación sin PYTHONPATH manual
- to_dict method now includes metadata section
# CHANGELOG — LANG_DESIGN_IDE

## [v0.2.0] — 2026-03-31 — Phase 1 Complete

### Added
- AXES/phase1/: 11 axes implementados (axis_token, axis_scan_graph, axis_list,
  axis_index, axis_exception, axis_method, axis_peek, axis_cli_gui,
  axis_print_exec, axis_dicc_def, axis_lang_file)
- AXES/phase1/__init__.py exportando las 11 clases
- TESTS/unit/run_all.py para ejecución sin pytest
- TESTS/unit/test_axes_phase1.py (integración de axes)

### Changed
- TESTS/unit/: migrados 8 archivos de pytest → unittest puro
- requirements.txt: pytest comentado como opcional

### Fixed
- Duplicación de árbol eliminada (cleanup_duplicates.sh ejecutado)

### Meta
- 101 tests pasando
- Cobertura >= 90% en CORE/ y AXES/phase1/
- Sin dependencias externas en AXES/phase1/ (stdlib puro)

## [v0.1.0] — baseline
- CORE: lexer, token, parser, grammar
- TOOLS: scanner, graph, validator
- SECURITY: auth, quantum, compliance
