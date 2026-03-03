from z3 import *
import re

class SymbolicEngine:
    """
    Converts English rules into logical constraints and checks consistency.
    """
    
    def __init__(self, quiet=False):
        self.quiet = quiet
        self.solver = Solver()
        self.rules = []
        self.constraints = []
        self.assumptions = []
        self.Entity = DeclareSort('Entity')
        self.predicates = {}
        self.constants = {}
        if not quiet:
            print("✅ Symbolic Engine initialized")
    
    def add_rule(self, rule_text):
        print(f"\n📝 Adding rule: '{rule_text}'")
        constraint = self._parse_rule(rule_text)
        if constraint is not None:
            # Create a fresh boolean variable for this rule (for unsat core)
            p = Bool(f"rule_{len(self.rules)}")
            self.assumptions.append(p)
            # Add the implication: p => constraint
            # This way, if p is true, the constraint must hold.
            self.solver.add(Implies(p, constraint))
            self.rules.append(rule_text)
            self.constraints.append(constraint)
            print("   ✓ Rule added successfully")
            return True
        else:
            print("   ✗ Failed to parse rule")
            return False
    
    def _parse_rule(self, text):
        text = text.lower().strip()
        
        # Pattern 1: "All X are Y" or "All X can Y"
        match = re.match(r'all (\w+) (?:are|can) (\w+)', text)
        if match:
            return self._parse_all(match.group(1), match.group(2))

        

        
        # Pattern 2: "X are Y" (e.g., "penguins are birds")
        match = re.match(r'(\w+) are (\w+)', text)
        if match:
            return self._parse_is_a(match.group(1), match.group(2))
        
        # Pattern 3: "X cannot Y" (e.g., "penguins cannot fly")
        match = re.match(r'(\w+) cannot (\w+)', text)
        if match:
            return self._parse_cannot(match.group(1), match.group(2))
        
        # Pattern 4: "No X are Y" (e.g., "no birds are mammals")
        match = re.match(r'no (\w+) are (\w+)', text)
        if match:
            return self._parse_no(match.group(1), match.group(2))
            
        # Pattern 5: "If X then Y" (e.g., "if it rains then ground is wet")
        match = re.match(r'if (.+) then (.+)', text)
        if match:
            return self._parse_if_then(match.group(1), match.group(2))
    
        # Pattern 6: "X or Y" (e.g., "work from office or work from home")
        # This is tricky because we need to split the rule into two parts.
        # We'll treat it as a disjunction between two statements.
        match = re.match(r'(.+) or (.+)', text)
        if match:
            return self._parse_or(match.group(1), match.group(2))
    
        # Pattern 7: "Not X" (e.g., "not all birds can fly")
        # This can be handled by applying Not to a parsed sub-rule.
        if text.startswith("not "):
            sub_rule = text[4:]  # remove "not "
            sub_constraint = self._parse_rule(sub_rule)
            if sub_constraint is not None:
                return Not(sub_constraint)
            
        # Pattern: "X is not Y" or "X are not Y"
        match = re.match(r'(\w+) (?:is|are) not (\w+)', text)
        if match:
            return self._parse_is_not(match.group(1), match.group(2))
        
        
        # Pattern: "X is Y" (e.g., "it rains")
        match = re.match(r'(\w+) is (\w+)', text)
        if match:
            return self._parse_is_a(match.group(1), match.group(2))
        
        
        print(f"   ⚠ No pattern matches: '{text}'")
        return None
    
    def _parse_if_then(self, antecedent, consequent):
        """If antecedent then consequent."""
        # Convert antecedent and consequent to constraints
        ant = self._parse_rule(antecedent)
        cons = self._parse_rule(consequent)
        if ant is None or cons is None:
            print(f"   ⚠ Could not parse parts of if-then: '{antecedent}' -> '{consequent}'")
            return None
        # Implication: ant => cons
        return Implies(ant, cons)

    def _parse_or(self, left, right):
        """Left or right."""
        lc = self._parse_rule(left)
        rc = self._parse_rule(right)
        if lc is None or rc is None:
            print(f"   ⚠ Could not parse parts of or: '{left}' or '{right}'")
            return None
        return Or(lc, rc)

    def _get_predicate(self, name):
        """Get or create a unary predicate (function from Entity to Bool)."""
        if name not in self.predicates:
            self.predicates[name] = Function(name, self.Entity, BoolSort())
        return self.predicates[name]
    
    def _parse_all(self, subject, property):
        """All subject have property."""
        P = self._get_predicate(subject)
        Q = self._get_predicate(property)
        x = Const('x', self.Entity)
        # For all x, if P(x) then Q(x)
        return ForAll([x], Implies(P(x), Q(x)))
    
    def _parse_is_a(self, instance, class_):
        """Instance is a class_."""
        # We treat instance as a specific entity, but we haven't introduced constants yet.
        # For simplicity, we'll assume instance is a constant of type Entity.
        # But to keep it first-order, we can treat "penguins" as a predicate as well.
        # Alternatively, we can create a constant. Let's use a constant.
        # We'll need to create a constant for each named individual.
        # For now, let's treat "penguins" as a predicate that applies to a specific constant? That's messy.
        # Better: introduce a constant for the individual.
        # We'll create a fresh constant for each instance.
        ind = Const(instance, self.Entity)  # creates a constant named 'penguins'
        C = self._get_predicate(class_)
        return C(ind)
    
    def _parse_cannot(self, instance, action):
        """Instance cannot perform action."""
        ind = Const(instance, self.Entity)
        A = self._get_predicate(action)
        return Not(A(ind))
    
    def _parse_no(self, class1, class2):
        """No class1 are class2."""
        P = self._get_predicate(class1)
        Q = self._get_predicate(class2)
        x = Const('x', self.Entity)
        # For all x, if P(x) then not Q(x)
        return ForAll([x], Implies(P(x), Not(Q(x))))
    
    def _parse_is_not(self, instance, property):
        ind = self._get_constant(instance)
        P = self._get_predicate(property)
        return Not(P(ind))
    
    
    
    def check_consistency(self):
        """Check consistency and return (is_consistent, conflicting_rule_indices)."""
        # To check consistency, we assume all rules are active (all p true)
        assumptions = [p for p in self.assumptions]
        result = self.solver.check(*assumptions)
        if result == sat:
            print("\n✅ All rules are consistent (SAT)")
            return True, []
        else:
            print("\n❌ Conflict detected! Rules are inconsistent (UNSAT)")
            # Get the unsat core (subset of assumptions that caused unsat)
            core = self.solver.unsat_core()
            # core is a list of assumption variables that are in the conflict
            conflicting_indices = []
            for p in core:
                # Extract index from variable name (e.g., "rule_2" -> 2)
                name = p.decl().name()
                if name.startswith("rule_"):
                    idx = int(name[5:])
                    conflicting_indices.append(idx)
            print(f"   Conflicting rule indices: {conflicting_indices}")
            for idx in conflicting_indices:
                print(f"   - {self.rules[idx]}")
            return False, conflicting_indices
        
    def get_model(self):
        """If consistent, return a model (example assignment)."""
        if self.solver.check() == sat:
            return self.solver.model()
        return None