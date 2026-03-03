# tests/test_ml.py
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from apex import APEX

def test_ml_prediction():
    apex = APEX()
    
    # Consistent rule set
    rules_consistent = [
        "All birds have feathers",
        "Eagles are birds",
        "Eagles have feathers"
    ]
    prob = apex.predict_stability(rules_consistent)
    print(f"Consistent set - probability of conflict: {prob:.3f}")
    
    # Inconsistent rule set
    rules_inconsistent = [
        "All birds can fly",
        "Penguins are birds",
        "Penguins cannot fly"
    ]
    prob = apex.predict_stability(rules_inconsistent)
    print(f"Inconsistent set - probability of conflict: {prob:.3f}")

if __name__ == "__main__":
    test_ml_prediction()