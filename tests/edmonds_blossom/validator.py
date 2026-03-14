"""Validator for Edmonds' Blossom — semantic validation.

Checks matching size, validity (no shared vertices), and edge existence.
"""

import os
import sys

import networkx as nx

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from common import read_lines, run_validator, parse_actual_dir


def validate(input_path, expected_path, actual_path):
    input_lines = read_lines(input_path)
    actual_lines = read_lines(actual_path)

    # Parse input graph
    n = int(input_lines[0].split()[1])
    edges = set()
    G = nx.Graph()
    G.add_nodes_from(range(n))
    for line in input_lines[1:]:
        parts = line.split()
        if parts[0] == "EDGE":
            u, v = int(parts[1]), int(parts[2])
            G.add_edge(u, v)
            edges.add((min(u, v), max(u, v)))

    # Compute expected max matching size
    expected_matching = nx.max_weight_matching(G, maxcardinality=True)
    expected_size = len(expected_matching)

    # Parse actual output
    if not actual_lines or all(l.strip() == "" for l in actual_lines):
        if expected_size == 0:
            return True, "PASS (empty matching)"
        return False, "Empty output but expected non-empty matching"

    try:
        actual_size = int(actual_lines[0])
    except ValueError:
        return False, f"Cannot parse matching size: '{actual_lines[0]}'"

    # Check size
    if actual_size != expected_size:
        return False, f"Matching size {actual_size} != expected {expected_size}"

    # Parse matched edges
    matched_edges = []
    matched_vertices = set()
    for line in actual_lines[1:]:
        parts = line.split()
        if len(parts) != 2:
            continue
        u, v = int(parts[0]), int(parts[1])
        edge = (min(u, v), max(u, v))

        # Check edge exists
        if edge not in edges:
            return False, f"Edge {edge} not in input graph"

        # Check no shared vertices
        if u in matched_vertices:
            return False, f"Vertex {u} appears in multiple matched edges"
        if v in matched_vertices:
            return False, f"Vertex {v} appears in multiple matched edges"
        matched_vertices.add(u)
        matched_vertices.add(v)
        matched_edges.append(edge)

    if len(matched_edges) != actual_size:
        return False, f"Declared size {actual_size} but found {len(matched_edges)} edges"

    return True, "PASS"


if __name__ == "__main__":
    algo_dir = os.path.dirname(os.path.abspath(__file__))
    actual_dir_name = parse_actual_dir()
    print("Edmonds' Blossom Validation:")
    passed = run_validator(algo_dir, validate, actual_dir_name=actual_dir_name)
    sys.exit(0 if passed else 1)
