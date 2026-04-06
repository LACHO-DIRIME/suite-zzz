"""
TESTS/unit/test_graph.py
Unit tests for the graph module
"""

import pytest
import sys
import os
import tempfile
import json
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from TOOLS.graph import LangGraph, GraphNode, GraphEdge, GraphAnalyzer

class TestLangGraph:
    """Test cases for LangGraph class"""
    
    def setup_method(self):
        """Setup for each test method"""
        self.graph = LangGraph()
        
        # Add test nodes
        self.node1 = GraphNode("node1", "Node 1", "keyword", {"type": "test"})
        self.node2 = GraphNode("node2", "Node 2", "rule", {"priority": 1})
        self.node3 = GraphNode("node3", "Node 3", "token", {"value": "test"})
        
        self.graph.add_node(self.node1)
        self.graph.add_node(self.node2)
        self.graph.add_node(self.node3)
    
    def test_add_node_and_edge(self):
        """Test adding nodes and edges"""
        # Test nodes were added
        assert len(self.graph.nodes) == 3
        assert "node1" in self.graph.nodes
        assert "node2" in self.graph.nodes
        assert "node3" in self.graph.nodes
        
        # Add edge
        edge = GraphEdge("node1", "node2", "depends_on", 0.8)
        self.graph.add_edge(edge)
        
        assert len(self.graph.edges) == 1
        assert edge in self.graph.edges
    
    def test_get_neighbors(self):
        """Test getting neighbors of a node"""
        edge1 = GraphEdge("node1", "node2", "depends_on", 0.8)
        edge2 = GraphEdge("node1", "node3", "produces", 0.5)
        self.graph.add_edge(edge1)
        self.graph.add_edge(edge2)
        
        neighbors = self.graph.get_neighbors("node1")
        neighbor_ids = [n.id for n in neighbors]
        
        assert len(neighbors) == 2
        assert "node2" in neighbor_ids
        assert "node3" in neighbor_ids
    
    def test_has_cycle_true(self):
        """Test cycle detection with cycle"""
        # Create a cycle: node1 -> node2 -> node3 -> node1
        self.graph.add_edge(GraphEdge("node1", "node2", "depends_on", 1.0))
        self.graph.add_edge(GraphEdge("node2", "node3", "depends_on", 1.0))
        self.graph.add_edge(GraphEdge("node3", "node1", "depends_on", 1.0))
        
        assert self.graph.has_cycle() == True
    
    def test_has_cycle_false(self):
        """Test cycle detection without cycle"""
        # Create a DAG: node1 -> node2 -> node3
        self.graph.add_edge(GraphEdge("node1", "node2", "depends_on", 1.0))
        self.graph.add_edge(GraphEdge("node2", "node3", "depends_on", 1.0))
        
        assert self.graph.has_cycle() == False
    
    def test_topological_sort(self):
        """Test topological sorting"""
        # Create a DAG
        self.graph.add_edge(GraphEdge("node1", "node2", "depends_on", 1.0))
        self.graph.add_edge(GraphEdge("node2", "node3", "depends_on", 1.0))
        
        sorted_nodes = self.graph.topological_sort()
        
        assert len(sorted_nodes) == 3
        assert sorted_nodes[0] == "node1"  # node1 must come first
        assert sorted_nodes[-1] == "node3"   # node3 must come last
        assert sorted_nodes.index("node1") < sorted_nodes.index("node2")
        assert sorted_nodes.index("node2") < sorted_nodes.index("node3")
    
    def test_topological_sort_with_cycle(self):
        """Test topological sort with cycle should raise error"""
        # Create a cycle
        self.graph.add_edge(GraphEdge("node1", "node2", "depends_on", 1.0))
        self.graph.add_edge(GraphEdge("node2", "node3", "depends_on", 1.0))
        self.graph.add_edge(GraphEdge("node3", "node1", "depends_on", 1.0))
        
        with pytest.raises(ValueError):
            self.graph.topological_sort()
    
    def test_shortest_path(self):
        """Test shortest path finding"""
        # Create a path: node1 -> node2 -> node3
        self.graph.add_edge(GraphEdge("node1", "node2", "depends_on", 1.0))
        self.graph.add_edge(GraphEdge("node2", "node3", "depends_on", 1.0))
        
        path = self.graph.shortest_path("node1", "node3")
        
        assert len(path) == 3
        assert path[0] == "node1"
        assert path[1] == "node2"
        assert path[2] == "node3"
    
    def test_shortest_path_no_path(self):
        """Test shortest path with no connection"""
        path = self.graph.shortest_path("node1", "node3")
        
        assert len(path) == 0  # No direct connection
    
    def test_get_node_types(self):
        """Test getting node type counts"""
        node_types = self.graph.get_node_types()
        
        assert "keyword" in node_types
        assert "rule" in node_types
        assert "token" in node_types
        assert node_types["keyword"] == 1
        assert node_types["rule"] == 1
        assert node_types["token"] == 1
    
    def test_get_edge_types(self):
        """Test getting edge type counts"""
        self.graph.add_edge(GraphEdge("node1", "node2", "depends_on", 0.8))
        self.graph.add_edge(GraphEdge("node2", "node3", "produces", 0.5))
        
        edge_types = self.graph.get_edge_types()
        
        assert "depends_on" in edge_types
        assert "produces" in edge_types
        assert edge_types["depends_on"] == 1
        assert edge_types["produces"] == 1
    
    def test_to_dict(self):
        """Test converting graph to dictionary"""
        self.graph.add_edge(GraphEdge("node1", "node2", "depends_on", 0.8))
        
        graph_dict = self.graph.to_dict()
        
        assert "nodes" in graph_dict
        assert "edges" in graph_dict
        assert "metadata" in graph_dict
        assert len(graph_dict["nodes"]) == 3
        assert len(graph_dict["edges"]) == 1
        assert graph_dict["metadata"]["node_count"] == 3
        assert graph_dict["metadata"]["edge_count"] == 1
    
    def test_save_and_load_file(self):
        """Test saving and loading graph from file"""
        self.graph.add_edge(GraphEdge("node1", "node2", "depends_on", 0.8))
        
        # Save to file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            temp_path = f.name
        
        try:
            self.graph.save_to_file(temp_path)
            
            # Load from file
            loaded_graph = LangGraph()
            loaded_graph.load_from_file(temp_path)
            
            assert len(loaded_graph.nodes) == 3
            assert len(loaded_graph.edges) == 1
            assert "node1" in loaded_graph.nodes
            assert "node2" in loaded_graph.nodes
            assert "node3" in loaded_graph.nodes
            
        finally:
            os.unlink(temp_path)

class TestGraphAnalyzer:
    """Test cases for GraphAnalyzer class"""
    
    def setup_method(self):
        """Setup for each test method"""
        self.analyzer = GraphAnalyzer()
        self.graph = LangGraph()
        
        # Create test graph
        node1 = GraphNode("A", "Node A", "keyword", {})
        node2 = GraphNode("B", "Node B", "rule", {})
        node3 = GraphNode("C", "Node C", "token", {})
        node4 = GraphNode("D", "Node D", "axis", {})
        
        self.graph.add_node(node1)
        self.graph.add_node(node2)
        self.graph.add_node(node3)
        self.graph.add_node(node4)
        
        # Add edges to create a DAG
        self.graph.add_edge(GraphEdge("A", "B", "depends_on", 1.0))
        self.graph.add_edge(GraphEdge("B", "C", "depends_on", 1.0))
        self.graph.add_edge(GraphEdge("A", "D", "produces", 0.5))
    
    def test_graph_analyzer_metrics(self):
        """Test graph analysis metrics"""
        analysis = self.analyzer.analyze(self.graph)
        
        assert "node_count" in analysis
        assert "edge_count" in analysis
        assert "has_cycle" in analysis
        assert "max_depth" in analysis
        assert "connected_components" in analysis
        assert "density" in analysis
        
        assert analysis["node_count"] == 4
        assert analysis["edge_count"] == 3
        assert analysis["has_cycle"] == False
        assert analysis["connected_components"] == 1
    
    def test_find_critical_path(self):
        """Test finding critical path"""
        critical_path = self.analyzer.find_critical_path(self.graph)
        
        assert len(critical_path) > 0
        assert "A" in critical_path
        assert "B" in critical_path
        assert "C" in critical_path
    
    def test_cluster_nodes(self):
        """Test node clustering"""
        clusters = self.analyzer.cluster_nodes(self.graph)
        
        assert "type_keyword" in clusters
        assert "type_rule" in clusters
        assert "type_token" in clusters
        assert "type_axis" in clusters
        
        assert len(clusters["type_keyword"]) == 1
        assert len(clusters["type_rule"]) == 1
        assert len(clusters["type_token"]) == 1
        assert len(clusters["type_axis"]) == 1
    
    def test_detect_anomalies(self):
        """Test anomaly detection"""
        # Add isolated node
        isolated = GraphNode("isolated", "Isolated", "keyword", {})
        self.graph.add_node(isolated)
        
        # Add self loop
        self.graph.add_edge(GraphEdge("A", "A", "self_loop", 1.0))
        
        anomalies = self.analyzer.detect_anomalies(self.graph)
        
        assert "isolated_nodes" in anomalies
        assert "self_loops" in anomalies
        assert "isolated" in anomalies["isolated_nodes"]
        assert len(anomalies["self_loops"]) > 0
    
    def test_suggest_optimizations(self):
        """Test optimization suggestions"""
        suggestions = self.analyzer.suggest_optimizations(self.graph)
        
        assert isinstance(suggestions, list)
        # Should not suggest removing cycles since our graph is a DAG
        assert not any("cycles" in suggestion for suggestion in suggestions)

if __name__ == "__main__":
    pytest.main([__file__])
