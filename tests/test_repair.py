# tests/test_repair.py
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from apex import APEX

def test_repair():
    print("="*50)
    print("TEST: Repair Suggestions")
    print("="*50)

    apex = APEX()
    rules = [
        "All birds can fly",
        "Penguins are birds",
        "Penguins cannot fly"
    ]
    apex.load_rules(rules)
    result = apex.analyze()
    print(f"Consistent? {result['consistent']}")
    if not result['consistent']:
        suggestions = apex.repair(max_suggestions=3)
        print("\n🔧 Repair suggestions:")
        for i, s in enumerate(suggestions, 1):
            print(f"{i}. {s}")
    else:
        print("✅ No conflicts to repair.")

if __name__ == "__main__":
    test_repair()