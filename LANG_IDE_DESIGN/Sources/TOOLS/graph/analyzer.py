"""
TOOLS/graph/analyzer.py
Graph theory tools and analysis for LANG_DESIGN_IDE
"""

from typing import Dict, List, Set, Tuple, Any
from collections import defaultdict, deque
import math
from .graph import LangGraph, GraphNode, GraphEdge

class GraphAnalyzer:
    """Graph analysis and metrics calculator"""
    
    def __init__(self):
        pass
    
    def analyze(self, graph: LangGraph) -> Dict[str, Any]:
        """Perform comprehensive graph analysis"""
        return {
            "node_count": len(graph.nodes),
            "edge_count": len(graph.edges),
            "has_cycle": graph.has_cycle(),
            "max_depth": self._calculate_max_depth(graph),
            "connected_components": len(graph.get_connected_components()),
            "density": self._calculate_density(graph),
            "node_types": graph.get_node_types(),
            "edge_types": graph.get_edge_types(),
            "critical_path": self.find_critical_path(graph),
            "clusters": self.cluster_nodes(graph),
            "centrality": self._calculate_centrality(graph)
        }
    
    def find_critical_path(self, graph: LangGraph) -> List[str]:
        """Find critical path in the graph using longest path algorithm"""
        if graph.has_cycle():
            return []
        
        # For DAG, find longest path using DP
        try:
            topo_order = graph.topological_sort()
            distances = {node_id: 0 for node_id in graph.nodes}
            predecessors = {node_id: None for node_id in graph.nodes}
            
            for node_id in topo_order:
                for edge in graph._adjacency_list[node_id]:
                    if distances[edge.target] < distances[node_id] + edge.weight:
                        distances[edge.target] = distances[node_id] + edge.weight
                        predecessors[edge.target] = node_id
            
            # Find node with maximum distance
            end_node = max(distances, key=distances.get)
            
            # Reconstruct path
            path = []
            current = end_node
            while current is not None:
                path.append(current)
                current = predecessors[current]
            
            return path[::-1]
        
        except ValueError:
            return []
    
    def cluster_nodes(self, graph: LangGraph) -> Dict[str, List[str]]:
        """Cluster nodes based on connectivity and type"""
        clusters = defaultdict(list)
        
        # Simple clustering by node type
        for node_id, node in graph.nodes.items():
            cluster_name = f"type_{node.node_type}"
            clusters[cluster_name].append(node_id)
        
        # Additional clustering by connectivity
        components = graph.get_connected_components()
        for i, component in enumerate(components):
            if len(component) > 1:
                cluster_name = f"component_{i}"
                clusters[cluster_name] = list(component)
        
        return dict(clusters)
    
    def _calculate_max_depth(self, graph: LangGraph) -> int:
        """Calculate maximum depth of the graph"""
        if graph.has_cycle():
            return -1  # Infinite depth for cyclic graphs
        
        try:
            topo_order = graph.topological_sort()
            distances = {node_id: 0 for node_id in graph.nodes}
            
            for node_id in topo_order:
                for edge in graph._adjacency_list[node_id]:
                    distances[edge.target] = max(distances[edge.target], 
                                               distances[node_id] + 1)
            
            return max(distances.values()) if distances else 0
        
        except ValueError:
            return -1
    
    def _calculate_density(self, graph: LangGraph) -> float:
        """Calculate graph density"""
        n = len(graph.nodes)
        m = len(graph.edges)
        
        if n <= 1:
            return 0.0
        
        # For directed graph
        max_edges = n * (n - 1)
        return m / max_edges
    
    def _calculate_centrality(self, graph: LangGraph) -> Dict[str, Dict[str, float]]:
        """Calculate various centrality measures"""
        return {
            "betweenness": self._betweenness_centrality(graph),
            "closeness": self._closeness_centrality(graph),
            "degree": self._degree_centrality(graph)
        }
    
    def _betweenness_centrality(self, graph: LangGraph) -> Dict[str, float]:
        """Calculate betweenness centrality for all nodes"""
        centrality = {node_id: 0.0 for node_id in graph.nodes}
        
        for source in graph.nodes:
            for target in graph.nodes:
                if source != target:
                    paths = self._find_all_shortest_paths(graph, source, target)
                    if paths:
                        for node_id in graph.nodes:
                            if node_id != source and node_id != target:
                                count = sum(1 for path in paths if node_id in path)
                                centrality[node_id] += count / len(paths)
        
        return centrality
    
    def _closeness_centrality(self, graph: LangGraph) -> Dict[str, float]:
        """Calculate closeness centrality for all nodes"""
        centrality = {}
        
        for node_id in graph.nodes:
            total_distance = 0
            reachable = 0
            
            for other_id in graph.nodes:
                if node_id != other_id:
                    path = graph.shortest_path(node_id, other_id)
                    if path:
                        total_distance += len(path) - 1
                        reachable += 1
            
            if reachable > 0:
                centrality[node_id] = reachable / total_distance
            else:
                centrality[node_id] = 0.0
        
        return centrality
    
    def _degree_centrality(self, graph: LangGraph) -> Dict[str, float]:
        """Calculate degree centrality for all nodes"""
        centrality = {}
        max_degree = 0
        
        # Calculate degrees
        degrees = {}
        for node_id in graph.nodes:
            degree = len(graph._adjacency_list[node_id])
            degrees[node_id] = degree
            max_degree = max(max_degree, degree)
        
        # Normalize
        if max_degree > 0:
            for node_id, degree in degrees.items():
                centrality[node_id] = degree / max_degree
        else:
            centrality = {node_id: 0.0 for node_id in graph.nodes}
        
        return centrality
    
    def _find_all_shortest_paths(self, graph: LangGraph, src: str, dst: str) -> List[List[str]]:
        """Find all shortest paths between two nodes"""
        if src not in graph.nodes or dst not in graph.nodes:
            return []
        
        # BFS to find all shortest paths
        queue = deque([(src, [src])])
        shortest_length = None
        paths = []
        
        while queue:
            current, path = queue.popleft()
            
            if shortest_length and len(path) > shortest_length:
                continue
            
            if current == dst:
                if not shortest_length:
                    shortest_length = len(path)
                paths.append(path)
                continue
            
            for edge in graph._adjacency_list[current]:
                if edge.target not in path:
                    queue.append((edge.target, path + [edge.target]))
        
        return paths
    
    def detect_anomalies(self, graph: LangGraph) -> Dict[str, List[str]]:
        """Detect graph anomalies"""
        anomalies = {
            "isolated_nodes": [],
            "dangling_edges": [],
            "self_loops": [],
            "parallel_edges": []
        }
        
        # Find isolated nodes
        for node_id in graph.nodes:
            if not graph._adjacency_list[node_id] and not any(
                edge.target == node_id for edge in graph.edges
            ):
                anomalies["isolated_nodes"].append(node_id)
        
        # Find self loops
        for edge in graph.edges:
            if edge.source == edge.target:
                anomalies["self_loops"].append(f"{edge.source} -> {edge.target}")
        
        # Find parallel edges
        edge_pairs = defaultdict(list)
        for edge in graph.edges:
            key = (edge.source, edge.target)
            edge_pairs[key].append(edge)
        
        for (src, dst), edges in edge_pairs.items():
            if len(edges) > 1:
                anomalies["parallel_edges"].append(f"{src} -> {dst} ({len(edges)} edges)")
        
        return anomalies
    
    def suggest_optimizations(self, graph: LangGraph) -> List[str]:
        """Suggest graph optimizations"""
        suggestions = []
        
        # Check for cycles
        if graph.has_cycle():
            suggestions.append("Consider removing cycles to enable topological sorting")
        
        # Check density
        density = self._calculate_density(graph)
        if density < 0.1:
            suggestions.append("Graph is very sparse, consider adding more connections")
        elif density > 0.8:
            suggestions.append("Graph is very dense, consider removing redundant edges")
        
        # Check for isolated nodes
        anomalies = self.detect_anomalies(graph)
        if anomalies["isolated_nodes"]:
            suggestions.append(f"Connect isolated nodes: {', '.join(anomalies['isolated_nodes'][:5])}")
        
        # Check for self loops
        if anomalies["self_loops"]:
            suggestions.append("Remove self loops unless they represent valid recursion")
        
        return suggestions

# Export the main class
__all__ = ['GraphAnalyzer']
