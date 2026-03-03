# ml/features.py
import networkx as nx
import numpy as np
from typing import List, Set

def extract_features(rules: List[str], graph: nx.Graph = None) -> np.ndarray:
    """
    Extract numerical features from a list of rules.
    If graph is provided, use it for graph-based features.
    """
    features = []
    
    # 1. Number of rules
    num_rules = len(rules)
    features.append(num_rules)
    
    # 2. Negation count (rules containing 'not', 'cannot', 'no')
    negation_keywords = ['not', 'cannot', "can't", 'no']
    negation_count = sum(1 for r in rules if any(kw in r.lower() for kw in negation_keywords))
    features.append(negation_count)
    
    # 3. Unique predicates (simple: extract all words except stopwords)
    stopwords = {'all', 'are', 'can', 'cannot', 'no', 'if', 'then', 'or', 'is', 'not', 'the', 'a', 'an'}
    all_words = set()
    for r in rules:
        words = set(r.lower().split()) - stopwords
        all_words.update(words)
    unique_predicates = len(all_words)
    features.append(unique_predicates)
    
    # 4. Average rule length (in words)
    avg_length = np.mean([len(r.split()) for r in rules]) if rules else 0
    features.append(avg_length)
    
    # 5. Graph-based features (if graph provided)
    if graph is not None:
        # Dependency depth: longest shortest path in graph
        if nx.is_connected(graph):
            depth = nx.diameter(graph)
        else:
            # take max diameter over components
            components = nx.connected_components(graph)
            depth = max((nx.diameter(graph.subgraph(comp)) for comp in components), default=0)
        features.append(depth)
        
        # Cycle count
        try:
            cycles = list(nx.simple_cycles(graph.to_directed()))
            cycle_count = len(cycles)
        except:
            cycle_count = 0
        features.append(cycle_count)
    else:
        # Placeholder if graph not available
        features.append(0)  # depth
        features.append(0)  # cycle count
    
    return np.array(features, dtype=float)