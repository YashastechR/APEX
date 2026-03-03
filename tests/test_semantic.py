# tests/test_semantic.py
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from apex import APEX

def test_semantic():
    apex = APEX()
    rules = [
        "Maximize profit",
        "Minimize environmental impact",
        "All employees must work from office",
        "Employees can work from home"
    ]
    # Use a lower threshold because these sentences are not extremely similar
    tension = apex.detect_semantic_tension(rules, threshold=0.4)
    print("Semantic tension pairs:", tension["pairs"])

if __name__ == "__main__":
    test_semantic()