# tests/test_graph.py
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from core.symbolic_engine import SymbolicEngine
from graph.dependency_graph import DependencyGraph

def test_graph():
    engine = SymbolicEngine()
    rules = [
        "All birds can fly",
        "Penguins are birds",
        "Penguins cannot fly",
        "All mammals have hair",
        "Dogs are mammals",
        "Dogs bark"
    ]
    
    for r in rules:
        engine.add_rule(r)
    
    consistent, conflicts = engine.check_consistency()
    print(f"Consistent: {consistent}, Conflicts: {conflicts}")
    
    # Build graph
    dg = DependencyGraph()
    dg.build_from_rules(rules, engine)
    
    # Find clusters among conflicts
    if conflicts:
        clusters = dg.find_conflict_clusters(conflicts)
        print(f"Conflict clusters: {clusters}")
    
    # Visualize
    dg.visualize_matplotlib(highlight_conflicts=conflicts)
    # or use plotly: dg.visualize_plotly(conflicts)

if __name__ == "__main__":
    test_graph()