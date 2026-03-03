# graph/dependency_graph.py
import networkx as nx
import matplotlib.pyplot as plt
from typing import List, Dict, Any
import plotly.graph_objects as go

class DependencyGraph:
    """
    Builds a graph of rules based on shared predicates/constants.
    Nodes are rules, edges indicate they share at least one predicate or constant.
    """
    
    def __init__(self):
        self.graph = nx.Graph()
        self.rule_texts = []
        self.rule_predicates = []  # list of sets of predicates per rule
    
    def build_from_rules(self, rules: List[str], engine=None):
        """
        Analyze rules to extract predicates/constants they mention.
        If engine is provided, use its known predicates and constants.
        Otherwise, do simple keyword extraction.
        """
        self.rule_texts = rules
        self.rule_predicates = []
        
        for rule in rules:
            # Very simple extraction: get all words (lowercase) that are not stopwords
            words = set(rule.lower().split())
            # Remove common stopwords
            stopwords = {'all', 'are', 'can', 'cannot', 'no', 'if', 'then', 'or', 'is', 'not'}
            predicates = words - stopwords
            self.rule_predicates.append(predicates)
        
        # Add nodes
        for i, rule in enumerate(rules):
            self.graph.add_node(i, text=rule)
        
        # Add edges if rules share predicates
        for i in range(len(rules)):
            for j in range(i+1, len(rules)):
                if self.rule_predicates[i] & self.rule_predicates[j]:
                    # share at least one predicate
                    self.graph.add_edge(i, j, weight=len(self.rule_predicates[i] & self.rule_predicates[j]))
        
        return self.graph
    
    def find_conflict_clusters(self, conflicting_indices: List[int]):
        """
        Given a list of conflicting rule indices, find connected components
        within the subgraph of conflicting nodes.
        Returns list of clusters (lists of indices).
        """
        if not conflicting_indices:
            return []
        # Induce subgraph
        subgraph = self.graph.subgraph(conflicting_indices)
        # Get connected components
        components = list(nx.connected_components(subgraph))
        return [list(comp) for comp in components]
    
    def visualize_matplotlib(self, highlight_conflicts=None):
        """Simple visualization using matplotlib."""
        pos = nx.spring_layout(self.graph)
        plt.figure(figsize=(10, 8))
        
        # Draw all nodes
        nx.draw_networkx_nodes(self.graph, pos, node_color='lightblue', node_size=500)
        nx.draw_networkx_edges(self.graph, pos, alpha=0.5)
        nx.draw_networkx_labels(self.graph, pos, labels={i: f"R{i}" for i in self.graph.nodes()})
        
        # Highlight conflicting nodes if provided
        if highlight_conflicts:
            nx.draw_networkx_nodes(self.graph, pos, 
                                   nodelist=highlight_conflicts, 
                                   node_color='red', node_size=600)
        
        plt.title("Rule Dependency Graph")
        plt.axis('off')
        plt.show()
    
    def visualize_plotly(self, highlight_conflicts=None):
        """Interactive visualization with plotly."""
        pos = nx.spring_layout(self.graph, seed=42)
        
        # Create edge traces
        edge_x = []
        edge_y = []
        for u, v in self.graph.edges():
            x0, y0 = pos[u]
            x1, y1 = pos[v]
            edge_x.extend([x0, x1, None])
            edge_y.extend([y0, y1, None])
        
        edge_trace = go.Scatter(
            x=edge_x, y=edge_y,
            line=dict(width=0.5, color='#888'),
            hoverinfo='none',
            mode='lines'
        )
        
        # Create node traces
        node_x = []
        node_y = []
        node_text = []
        for node in self.graph.nodes():
            x, y = pos[node]
            node_x.append(x)
            node_y.append(y)
            node_text.append(f"Rule {node}: {self.rule_texts[node][:50]}...")
        
        node_trace = go.Scatter(
            x=node_x, y=node_y,
            mode='markers+text',
            text=[f"R{i}" for i in self.graph.nodes()],
            textposition="top center",
            hovertext=node_text,
            marker=dict(
                showscale=False,
                color='lightblue',
                size=20,
                line=dict(color='black', width=1)
            )
        )
        
        # Highlight conflicts
        if highlight_conflicts:
            conflict_x = [pos[i][0] for i in highlight_conflicts]
            conflict_y = [pos[i][1] for i in highlight_conflicts]
            conflict_trace = go.Scatter(
                x=conflict_x, y=conflict_y,
                mode='markers',
                marker=dict(color='red', size=25, symbol='circle'),
                name='Conflicting rules'
            )
            fig = go.Figure(data=[edge_trace, node_trace, conflict_trace])
        else:
            fig = go.Figure(data=[edge_trace, node_trace])
        
        fig.update_layout(
            title="Rule Dependency Graph",
            showlegend=False,
            hovermode='closest',
            xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            yaxis=dict(showgrid=False, zeroline=False, showticklabels=False)
        )
        fig.show()