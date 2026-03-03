# apex.py
import joblib
import os
from core.symbolic_engine import SymbolicEngine
from graph.dependency_graph import DependencyGraph
from ml.features import extract_features
from nlp.semantic_detector import SemanticDetector
from core.repair_optimizer import RepairOptimizer

class APEX:
    def __init__(self, model_path="data/models/conflict_predictor.pkl"):
        self.engine = SymbolicEngine()
        self.graph = DependencyGraph()
        self.semantic = SemanticDetector()
        self.repair_optimizer = None
        self.model = None
        if os.path.exists(model_path):
            self.model = joblib.load(model_path)
            print("ML predictor loaded.")
        else:
            print("No ML predictor found. Train one first.")
    
    def load_rules(self, rule_list):
        for rule in rule_list:
            self.engine.add_rule(rule)
    
    def analyze(self):
        consistent, conflicts = self.engine.check_consistency()
        self.graph.build_from_rules(self.engine.rules, self.engine)
        clusters = self.graph.find_conflict_clusters(conflicts)
        
        result = {
            "consistent": consistent,
            "conflicts": conflicts,
            "clusters": clusters,
            "rule_count": len(self.engine.rules)
        }
        return result
    
    def predict_stability(self, rules):
        """
        Use ML to predict inconsistency probability.
        Handles models that may have only one class.
        """
        if self.model is None:
            return None
        # Build graph for features
        dg = DependencyGraph()
        graph = dg.build_from_rules(rules)
        features = extract_features(rules, graph).reshape(1, -1)
        proba = self.model.predict_proba(features)[0]
        if len(proba) == 1:
            # Model has only one class – return that class as probability
            return float(self.model.classes_[0])
        else:
            # Probability of inconsistent (class 1)
            return proba[1]
        
    def detect_semantic_tension(self, rules=None, threshold=0.7):
        """Detect non-logical tensions between rules."""
        if rules is None:
            rules = self.engine.rules
        tension_pairs = self.semantic.find_tension_pairs(rules, threshold)
        tension_graph = self.semantic.build_tension_graph(rules, threshold)
        return {
            "pairs": tension_pairs,
            "graph": tension_graph
        }
    
    def repair(self, max_suggestions=3):
        """
        Suggest minimal repairs to resolve conflicts in the current rule set.
        """
        if self.repair_optimizer is None:
            self.repair_optimizer = RepairOptimizer(self.engine)
        return self.repair_optimizer.suggest_repairs(max_suggestions)
    
    def visualize(self, conflicts):
        self.graph.visualize_matplotlib(conflicts)

# Example usage (same as before)
if __name__ == "__main__":
    apex = APEX()
    rules = [
        "All birds can fly",
        "Penguins are birds",
        "Penguins cannot fly"
    ]
    apex.load_rules(rules)
    result = apex.analyze()
    print(result)
    if not result["consistent"]:
        apex.visualize(result["conflicts"])
        print("\n🔧 Repair suggestions:")
        for suggestion in apex.repair():
            print("  " + suggestion)