# core/repair_optimizer.py

class RepairOptimizer:
    def __init__(self, engine):
        self.engine = engine

    def suggest_repairs(self, max_suggestions=3):
        """
        Generate repair suggestions for inconsistent rule sets.
        Returns a list of suggestion strings.
        """
        consistent, conflict_indices = self.engine.check_consistency()
        if consistent:
            return ["✅ System is already consistent. No repairs needed."]
        if not conflict_indices:
            return ["❌ Could not identify conflicting rules."]

        suggestions = []

        # 1. Removal suggestion (combined)
        removal_options = [f"Rule {idx}: '{self.engine.rules[idx]}'" for idx in conflict_indices]
        removal_text = f"🔴 Remove any ONE of these conflicting rules: " + "; ".join(removal_options)
        suggestions.append(removal_text)

        # 2. Modification suggestions (individual)
        for idx in conflict_indices:
            rule_text = self.engine.rules[idx]
            modified = self._modify_rule(rule_text)
            if modified and modified != rule_text:
                suggestions.append(f"🟡 Modify rule {idx}: change to '{modified}'")
                if len(suggestions) >= max_suggestions:
                    break

        return suggestions

    def _modify_rule(self, rule_text):
        """Apply simple heuristic transformations to a rule."""
        lower = rule_text.lower()

        if lower.startswith("all "):
            return rule_text.replace("All", "Some", 1)
        if " cannot " in lower:
            return rule_text.replace("cannot", "can")
        if lower.startswith("no "):
            return rule_text.replace("No", "Some", 1)
        if " are not " in lower:
            return rule_text.replace(" are not ", " are ")
        if lower.startswith("if "):
            parts = rule_text.split(" then ")
            if len(parts) == 2:
                return parts[1]
        return f"not ({rule_text})"