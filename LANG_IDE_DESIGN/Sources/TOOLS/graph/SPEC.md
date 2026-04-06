# TOOLS/graph — SPEC.md
# Depends on: AXES/phase1/axis_scan_graph.py

## GRAPH — Language dependency and relationship graph

### Interface

```python
class GraphNode:
    id: str
    label: str
    node_type: str         # "keyword", "rule", "token", "axis", "library"
    properties: dict

class GraphEdge:
    source: str            # node id
    target: str            # node id
    edge_type: str         # "depends_on", "produces", "validates", "maps_to"
    weight: float          # 0.0 - 1.0

class LangGraph:
    nodes: dict[str, GraphNode]
    edges: list[GraphEdge]

    def add_node(node: GraphNode)
    def add_edge(edge: GraphEdge)
    def get_neighbors(node_id: str) -> list[GraphNode]
    def has_cycle() -> bool
    def topological_sort() -> list[str]    # node ids in order
    def shortest_path(src: str, dst: str) -> list[str]
    def to_dict() -> dict
    def from_grammar(spec: GrammarSpec) -> LangGraph   # build from grammar

class GraphAnalyzer:
    def analyze(graph: LangGraph) -> dict
        # returns: { node_count, edge_count, has_cycle, max_depth,
        #            connected_components, density }
    def find_critical_path(graph: LangGraph) -> list[str]
    def cluster_nodes(graph: LangGraph) -> dict[str, list[str]]
```

## Files to create:
- TOOLS/graph/graph.py          ← LangGraph, GraphNode, GraphEdge
- TOOLS/graph/analyzer.py       ← GraphAnalyzer
- TOOLS/graph/__init__.py       ← exports all
- TESTS/unit/test_graph.py      ← unit tests

## Test spec:

```python
def test_add_node_and_edge()
def test_has_cycle_true()
def test_has_cycle_false()
def test_topological_sort()
def test_shortest_path()
def test_from_grammar_lacho()    # builds graph from 10197216LCH grammar
def test_graph_analyzer_metrics()
def test_cluster_nodes()
```
