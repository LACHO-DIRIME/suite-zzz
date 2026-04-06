"""
TOOLS/graph/graph.py
Language dependency and relationship graph for LANG_DESIGN_IDE
Depends on: AXES/phase1/axis_scan_graph.py
"""

from typing import Dict, List, Optional, Set, Tuple
from dataclasses import dataclass
import json
from collections import defaultdict, deque

@dataclass
class GraphNode:
    """Node in the language dependency graph"""
    id: str
    label: str
    node_type: str         # "keyword", "rule", "token", "axis", "library"
    properties: Dict[str, any]
    
    def __post_init__(self):
        if not self.properties:
            self.properties = {}
    
    def to_dict(self) -> dict:
        """Convert node to dictionary"""
        return {
            "id": self.id,
            "label": self.label,
            "node_type": self.node_type,
            "properties": self.properties
        }

@dataclass
class GraphEdge:
    """Edge in the language dependency graph"""
    source: str            # node id
    target: str            # node id
    edge_type: str         # "depends_on", "produces", "validates", "maps_to"
    weight: float          # 0.0 - 1.0
    
    def to_dict(self) -> dict:
        """Convert edge to dictionary"""
        return {
            "source": self.source,
            "target": self.target,
            "edge_type": self.edge_type,
            "weight": self.weight
        }

class LangGraph:
    """Language dependency and relationship graph"""
    
    def __init__(self):
        self.nodes: Dict[str, GraphNode] = {}
        self.edges: List[GraphEdge] = []
        self._adjacency_list: Dict[str, List[GraphEdge]] = defaultdict(list)
    
    def add_node(self, node_or_id):
        """Add a node to the graph (accepts GraphNode object or string id)"""
        if isinstance(node_or_id, GraphNode):
            self.nodes[node_or_id.id] = node_or_id
        elif isinstance(node_or_id, str):
            # Create node from string
            node = GraphNode(node_or_id, node_or_id, "keyword", {})
            self.nodes[node_or_id] = node
        else:
            raise TypeError("add_node expects GraphNode or string")
    
    def add_edge(self, edge_or_source, target=None, edge_type="depends_on", weight=0.5):
        """Add an edge to the graph (accepts GraphEdge object or string parameters)"""
        if isinstance(edge_or_source, GraphEdge):
            edge = edge_or_source
            self.edges.append(edge)
            self._adjacency_list[edge.source].append(edge)
        elif isinstance(edge_or_source, str) and target is not None:
            # Create edge from strings
            edge = GraphEdge(edge_or_source, target, edge_type, weight)
            self.edges.append(edge)
            self._adjacency_list[edge_or_source].append(edge)
        else:
            raise TypeError("add_edge expects GraphEdge or source/target strings")
    
    def get_neighbors(self, node_id: str) -> List[GraphNode]:
        """Get all neighbors of a node"""
        neighbors = []
        for edge in self._adjacency_list[node_id]:
            if edge.target in self.nodes:
                neighbors.append(self.nodes[edge.target])
        return neighbors
    
    def has_cycle(self) -> bool:
        """Check if the graph has cycles using DFS"""
        visited: Set[str] = set()
        rec_stack: Set[str] = set()
        
        def dfs(node_id: str) -> bool:
            visited.add(node_id)
            rec_stack.add(node_id)
            
            for edge in self._adjacency_list[node_id]:
                if edge.target not in visited:
                    if dfs(edge.target):
                        return True
                elif edge.target in rec_stack:
                    return True
            
            rec_stack.remove(node_id)
            return False
        
        for node_id in self.nodes:
            if node_id not in visited:
                if dfs(node_id):
                    return True
        return False
    
    def topological_sort(self) -> List[str]:
        """Return topological sort of node ids"""
        if self.has_cycle():
            raise ValueError("Cannot perform topological sort on graph with cycles")
        
        in_degree: Dict[str, int] = defaultdict(int)
        for node_id in self.nodes:
            in_degree[node_id] = 0
        
        for edge in self.edges:
            in_degree[edge.target] += 1
        
        queue = deque([node_id for node_id, degree in in_degree.items() if degree == 0])
        result = []
        
        while queue:
            node_id = queue.popleft()
            result.append(node_id)
            
            for edge in self._adjacency_list[node_id]:
                in_degree[edge.target] -= 1
                if in_degree[edge.target] == 0:
                    queue.append(edge.target)
        
        if len(result) != len(self.nodes):
            raise ValueError("Graph contains cycles")
        
        return result
    
    def shortest_path(self, src: str, dst: str) -> List[str]:
        """Find shortest path between two nodes using BFS"""
        if src not in self.nodes or dst not in self.nodes:
            return []
        
        visited: Set[str] = set()
        parent: Dict[str, str] = {}
        queue = deque([src])
        visited.add(src)
        
        while queue:
            current = queue.popleft()
            
            if current == dst:
                # Reconstruct path
                path = []
                while current != src:
                    path.append(current)
                    current = parent[current]
                path.append(src)
                return path[::-1]
            
            for edge in self._adjacency_list[current]:
                if edge.target not in visited:
                    visited.add(edge.target)
                    parent[edge.target] = current
                    queue.append(edge.target)
        
        return []
    
    def to_dict(self) -> dict:
        """Convert graph to dictionary format"""
        return {
            "nodes": [node.to_dict() for node in self.nodes.values()],
            "edges": [edge.to_dict() for edge in self.edges],
            "metadata": {
                "node_count": len(self.nodes),
                "edge_count": len(self.edges),
                "has_cycle": self.has_cycle()
            }
        }
    
    def from_grammar(self, spec) -> 'LangGraph':
        """Build graph from grammar specification"""
        # This would integrate with grammar module
        # For now, return empty graph
        return LangGraph()
    
    def get_node_types(self) -> Dict[str, int]:
        """Get count of nodes by type"""
        type_counts = defaultdict(int)
        for node in self.nodes.values():
            type_counts[node.node_type] += 1
        return dict(type_counts)
    
    def get_edge_types(self) -> Dict[str, int]:
        """Get count of edges by type"""
        type_counts = defaultdict(int)
        for edge in self.edges:
            type_counts[edge.edge_type] += 1
        return dict(type_counts)
    
    def get_connected_components(self) -> List[Set[str]]:
        """Get connected components using DFS"""
        visited: Set[str] = set()
        components = []
        
        def dfs(node_id: str, component: Set[str]):
            visited.add(node_id)
            component.add(node_id)
            
            for edge in self._adjacency_list[node_id]:
                if edge.target not in visited:
                    dfs(edge.target, component)
        
        for node_id in self.nodes:
            if node_id not in visited:
                component = set()
                dfs(node_id, component)
                components.append(component)
        
        return components
    
    def save_to_file(self, filepath: str):
        """Save graph to JSON file"""
        with open(filepath, 'w') as f:
            json.dump(self.to_dict(), f, indent=2)
    
    def load_from_file(self, filepath: str) -> 'LangGraph':
        """Load graph from JSON file"""
        with open(filepath, 'r') as f:
            data = json.load(f)
        
        # Clear current graph and load new data
        self.nodes.clear()
        self.edges.clear()
        self._adjacency_list.clear()
        
        for node_data in data.get('nodes', []):
            node = GraphNode(
                id=node_data['id'],
                label=node_data['label'],
                node_type=node_data['node_type'],
                properties=node_data.get('properties', {})
            )
            self.add_node(node)
        
        for edge_data in data.get('edges', []):
            edge = GraphEdge(
                source=edge_data['source'],
                target=edge_data['target'],
                edge_type=edge_data['edge_type'],
                weight=edge_data.get('weight', 1.0)
            )
            self.add_edge(edge)
        
        return self
    
    def analyze(self):
        """Analyze graph and return metrics (for prompt compatibility)"""
        from .analyzer import GraphAnalyzer
        analyzer = GraphAnalyzer()
        return analyzer.analyze(self)
    
    def to_dict(self) -> dict:
        """Convert graph to dictionary representation"""
        return {
            "nodes": [node.to_dict() for node in self.nodes.values()],
            "edges": [edge.to_dict() for edge in self.edges],
            "metadata": {
                "node_count": len(self.nodes),
                "edge_count": len(self.edges),
                "has_cycle": self.has_cycle()
            }
        }

# Export the main classes
__all__ = ['LangGraph', 'GraphNode', 'GraphEdge']

# Add alias for backward compatibility with prompt
Graph = LangGraph
