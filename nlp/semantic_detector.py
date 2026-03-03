# nlp/semantic_detector.py
import spacy
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
import networkx as nx
from typing import List, Tuple

class SemanticDetector:
    def __init__(self):
        print("Loading spaCy model...")
        self.nlp = spacy.load('en_core_web_md')
        print("Model loaded.")
    
    def encode_rules(self, rules: List[str]) -> np.ndarray:
        return np.array([self.nlp(rule).vector for rule in rules])
    
    def find_tension_pairs(self, rules: List[str], threshold=0.7) -> List[Tuple[int, int, float]]:
        if len(rules) < 2:
            return []
        embeddings = self.encode_rules(rules)
        sim_matrix = cosine_similarity(embeddings)
        tension_pairs = []
        for i in range(len(rules)):
            for j in range(i+1, len(rules)):
                sim = sim_matrix[i][j]
                if sim > threshold and self._are_opposing(rules[i], rules[j]):
                    tension_pairs.append((i, j, sim))
        return tension_pairs
    
    def _are_opposing(self, rule1: str, rule2: str) -> bool:
        rule1_lower = rule1.lower()
        rule2_lower = rule2.lower()
        opposing_pairs = [
            ('maximize', 'minimize'), ('increase', 'decrease'),
            ('raise', 'lower'), ('more', 'less'), ('up', 'down'),
            ('positive', 'negative'), ('profit', 'cost'), ('fast', 'slow'),
            ('always', 'never'), ('all', 'no'),
            ('office', 'home')
        ]
        for a, b in opposing_pairs:
            if (a in rule1_lower and b in rule2_lower) or (b in rule1_lower and a in rule2_lower):
                return True
        return False
    
    def build_tension_graph(self, rules: List[str], threshold=0.7) -> nx.Graph:
        tension_pairs = self.find_tension_pairs(rules, threshold)
        G = nx.Graph()
        for i, rule in enumerate(rules):
            G.add_node(i, text=rule)
        for i, j, sim in tension_pairs:
            G.add_edge(i, j, weight=sim)
        return G