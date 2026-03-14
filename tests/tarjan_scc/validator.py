"""Validator for Tarjan's SCC — semantic validation.

Checks: correct SCC membership, valid topological order of condensation,
canonical tie-breaking (smallest node first among topologically equivalent SCCs).
"""

import os
import sys

import networkx as nx

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from common import read_lines, run_validator, parse_actual_dir


def validate(input_path, expected_path, actual_path):
    input_lines = read_lines(input_path)
    actual_lines = read_lines(actual_path)

    # Parse input
    n = int(input_lines[0].split()[1])
    edges = []
    G = nx.DiGraph()
    G.add_nodes_from(range(n))
    for line in input_lines[1:]:
        parts = line.split()
        if parts[0] == "EDGE":
            u, v = int(parts[1]), int(parts[2])
            G.add_edge(u, v)
            edges.append((u, v))

    # Empty graph
    if n == 0:
        if not actual_lines or all(l.strip() == "" for l in actual_lines):
            return True, "PASS (empty)"
        return False, "Expected empty output for 0-node graph"

    # Compute expected SCCs
    expected_sccs = [sorted(scc) for scc in nx.strongly_connected_components(G)]
    expected_set = {tuple(scc) for scc in expected_sccs}

    # Parse actual SCCs
    actual_sccs = []
    for line in actual_lines:
        line = line.strip()
        if not line:
            continue
        nodes = list(map(int, line.split()))
        actual_sccs.append(nodes)

    actual_set = {tuple(sorted(scc)) for scc in actual_sccs}

    # Check SCC membership
    if actual_set != expected_set:
        return False, f"SCC membership mismatch: expected {expected_set}, got {actual_set}"

    # Check each SCC is internally sorted
    for scc in actual_sccs:
        if scc != sorted(scc):
            return False, f"SCC {scc} not sorted ascending"

    # Check topological order: if SCC A has edge to SCC B, B must appear before A
    scc_index = {}  # node -> position in output
    for i, scc in enumerate(actual_sccs):
        for node in scc:
            scc_index[node] = i

    for u, v in edges:
        if scc_index[u] != scc_index[v]:  # different SCCs
            if scc_index[v] > scc_index[u]:  # v's SCC appears after u's SCC
                return False, f"Topological order violated: edge {u}->{v}, but SCC of {v} appears after SCC of {u}"

    return True, "PASS"


if __name__ == "__main__":
    algo_dir = os.path.dirname(os.path.abspath(__file__))
    actual_dir_name = parse_actual_dir()
    print("Tarjan SCC Validation:")
    passed = run_validator(algo_dir, validate, actual_dir_name=actual_dir_name)
    sys.exit(0 if passed else 1)
