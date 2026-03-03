# ml/generate_data.py
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

import random
import pandas as pd
import numpy as np
from tqdm import tqdm
from core.symbolic_engine import SymbolicEngine
from graph.dependency_graph import DependencyGraph
from ml.features import extract_features

TEMPLATES = [
    "All {} are {}",
    "{} are {}",
    "{} cannot {}",
    "No {} are {}",
    "If {} then {}",
    "{} or {}",
]

CONCEPTS = ["birds", "mammals", "fish", "reptiles", "humans", "dogs", "cats",
            "eagles", "penguins", "whales", "bats", "flies", "swims", "walks",
            "has hair", "has feathers", "has scales", "lays eggs", "gives milk"]

def generate_random_rule():
    template = random.choice(TEMPLATES)
    if "All" in template:
        return template.format(random.choice(CONCEPTS), random.choice(CONCEPTS))
    elif "are" in template and template.count("{}") == 2:
        return template.format(random.choice(CONCEPTS), random.choice(CONCEPTS))
    elif "cannot" in template:
        return template.format(random.choice(CONCEPTS), random.choice(CONCEPTS))
    elif "No" in template:
        return template.format(random.choice(CONCEPTS), random.choice(CONCEPTS))
    elif "If" in template:
        return template.format(random.choice(CONCEPTS), random.choice(CONCEPTS))
    else:
        return template.format(random.choice(CONCEPTS), random.choice(CONCEPTS))

def generate_inconsistent_set():
    """Known inconsistent rule set."""
    return [
        "All birds can fly",
        "Penguins are birds",
        "Penguins cannot fly"
    ]

def generate_consistent_set():
    """Known consistent rule set."""
    return [
        "All birds have feathers",
        "Eagles are birds",
        "Eagles have feathers"
    ]

def generate_rule_set(mode='random'):
    if mode == 'random':
        num = random.randint(3, 10)
        return [generate_random_rule() for _ in range(num)]
    elif mode == 'inconsistent':
        return generate_inconsistent_set()
    elif mode == 'consistent':
        return generate_consistent_set()

def label_rule_set(rules):
    engine = SymbolicEngine(quiet=True)
    for r in rules:
        engine.add_rule(r)
    consistent, _ = engine.check_consistency()
    return 0 if consistent else 1

def create_dataset(num_samples=500, output_file="data/training_data.csv"):
    data = []
    # Mix: 70% random, 15% consistent, 15% inconsistent
    num_random = int(num_samples * 0.7)
    num_consistent = int(num_samples * 0.15)
    num_inconsistent = num_samples - num_random - num_consistent

    for _ in tqdm(range(num_random), desc="Random"):
        rules = generate_rule_set('random')
        dg = DependencyGraph()
        graph = dg.build_from_rules(rules)
        features = extract_features(rules, graph)
        label = label_rule_set(rules)
        data.append(list(features) + [label])

    for _ in tqdm(range(num_consistent), desc="Consistent"):
        rules = generate_rule_set('consistent')
        dg = DependencyGraph()
        graph = dg.build_from_rules(rules)
        features = extract_features(rules, graph)
        data.append(list(features) + [0])

    for _ in tqdm(range(num_inconsistent), desc="Inconsistent"):
        rules = generate_rule_set('inconsistent')
        dg = DependencyGraph()
        graph = dg.build_from_rules(rules)
        features = extract_features(rules, graph)
        data.append(list(features) + [1])

    columns = ['num_rules', 'negation_count', 'unique_predicates', 'avg_length',
               'depth', 'cycle_count', 'label']
    df = pd.DataFrame(data, columns=columns)
    df.to_csv(output_file, index=False)
    print(f"Dataset saved to {output_file}")
    print("Label distribution:")
    print(df['label'].value_counts())
    return df

if __name__ == "__main__":
    create_dataset(500)