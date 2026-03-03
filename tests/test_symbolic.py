# tests/test_symbolic.py
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from core.symbolic_engine import SymbolicEngine

def test_bird_penguin():
    print("="*50)
    print("TEST: Bird/Penguin contradiction")
    print("="*50)
    
    engine = SymbolicEngine()
    
    # Add rules
    engine.add_rule("All birds can fly")
    engine.add_rule("Penguins are birds")
    engine.add_rule("Penguins cannot fly")
    
    # Check consistency
    consistent, core = engine.check_consistency()
    
    if consistent:
        print("\n❌ ERROR: Rules should be inconsistent, but got consistent!")
    else:
        print("\n✅ PASS: Rules are inconsistent as expected.")
    
    return engine

def test_consistent():
    print("\n" + "="*50)
    print("TEST: Consistent rules")
    print("="*50)
    
    engine = SymbolicEngine()
    engine.add_rule("All birds can fly")
    engine.add_rule("Penguins are birds")
    # No conflicting rule
    
    consistent, core = engine.check_consistency()
    if consistent:
        print("\n✅ PASS: Rules are consistent as expected.")
    else:
        print("\n❌ ERROR: Rules should be consistent, but got inconsistent!")
    
    return engine

def test_if_then():
    print("\n" + "="*50)
    print("TEST: If-then rules")
    print("="*50)
    
    engine = SymbolicEngine()
    engine.add_rule("if it rains then ground is wet")
    engine.add_rule("it rains")
    engine.add_rule("ground is not wet")  # We need to parse "is not"
    
    consistent, conflicts = engine.check_consistency()
    if not consistent:
        print("\n✅ PASS: Conflict detected as expected.")
        print(f"Conflicting rules: {conflicts}")
    else:
        print("\n❌ ERROR: Should be inconsistent.")
    
    return engine

if __name__ == "__main__":
    test_bird_penguin()