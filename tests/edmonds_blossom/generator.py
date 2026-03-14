"""Generate Edmonds' Blossom Algorithm test cases using networkx."""

import os
import sys
import random

import networkx as nx

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from common import ensure_dirs, write_test


def compute_matching(n, edges):
    """Compute maximum matching using networkx."""
    if n == 0:
        return 0, []

    G = nx.Graph()
    G.add_nodes_from(range(n))
    for u, v in edges:
        G.add_edge(u, v)

    matching = nx.max_weight_matching(G, maxcardinality=True)
    matched_edges = []
    for u, v in matching:
        edge = (min(u, v), max(u, v))
        matched_edges.append(edge)
    matched_edges.sort()
    return len(matched_edges), matched_edges


def make_test(n, edges):
    input_lines = [f"NODES {n}"]
    for u, v in edges:
        input_lines.append(f"EDGE {u} {v}")

    size, matched = compute_matching(n, edges)
    output_lines = [str(size)]
    for u, v in matched:
        output_lines.append(f"{u} {v}")

    return input_lines, output_lines


def petersen_edges():
    """Return edges of the Petersen graph."""
    outer = [(i, (i + 1) % 5) for i in range(5)]
    inner = [(5 + i, 5 + (i + 2) % 5) for i in range(5)]
    spokes = [(i, i + 5) for i in range(5)]
    return outer + inner + spokes


def generate(base_dir):
    ensure_dirs(base_dir)

    # 01: 2 nodes, 1 edge
    write_test(base_dir, 1, *make_test(2, [(0, 1)]))

    # 02: 1 node, no edges
    write_test(base_dir, 2, *make_test(1, []))

    # 03: 0 nodes
    write_test(base_dir, 3, *make_test(0, []))

    # 04: Path 0-1-2
    write_test(base_dir, 4, *make_test(3, [(0, 1), (1, 2)]))

    # 05: K(2,2)
    write_test(base_dir, 5, *make_test(4, [(0, 2), (0, 3), (1, 2), (1, 3)]))

    # 06: K(3,3)
    edges = [(i, j + 3) for i in range(3) for j in range(3)]
    write_test(base_dir, 6, *make_test(6, edges))

    # 07: Triangle
    write_test(base_dir, 7, *make_test(3, [(0, 1), (1, 2), (2, 0)]))

    # 08: Pentagon
    write_test(base_dir, 8, *make_test(5, [(i, (i + 1) % 5) for i in range(5)]))

    # 09: Triangle with pendant
    write_test(base_dir, 9, *make_test(4, [(0, 1), (1, 2), (2, 0), (2, 3)]))

    # 10: Nested blossom (5-cycle + inner triangle)
    edges = [(i, (i + 1) % 5) for i in range(5)]
    edges += [(5, 0), (5, 1), (5, 2)]  # inner triangle with outer nodes
    write_test(base_dir, 10, *make_test(6, edges))

    # 11: Two triangles connected
    write_test(base_dir, 11, *make_test(6, [
        (0, 1), (1, 2), (2, 0), (3, 4), (4, 5), (5, 3), (2, 3)
    ]))

    # 12: K5
    edges = [(i, j) for i in range(5) for j in range(i + 1, 5)]
    write_test(base_dir, 12, *make_test(5, edges))

    # 13: K4
    edges = [(i, j) for i in range(4) for j in range(i + 1, 4)]
    write_test(base_dir, 13, *make_test(4, edges))

    # 14: Petersen graph
    write_test(base_dir, 14, *make_test(10, petersen_edges()))

    # 15: Disconnected: triangle + K(2,2)
    write_test(base_dir, 15, *make_test(7, [
        (0, 1), (1, 2), (2, 0),  # triangle
        (3, 5), (3, 6), (4, 5), (4, 6)  # K(2,2)
    ]))

    # 16: 7-cycle
    write_test(base_dir, 16, *make_test(7, [(i, (i + 1) % 7) for i in range(7)]))

    # 17: Barbell (two triangles + path)
    write_test(base_dir, 17, *make_test(8, [
        (0, 1), (1, 2), (2, 0),  # triangle 1
        (2, 3), (3, 4),          # path
        (4, 5), (5, 6), (6, 7), (7, 5)  # triangle 2 (5,6,7) + edge to 4
    ]))

    # 18: Graph with isolated nodes
    write_test(base_dir, 18, *make_test(6, [(0, 1), (2, 3)]))

    # 19: Star graph
    write_test(base_dir, 19, *make_test(6, [(0, i) for i in range(1, 6)]))

    # 20: Random general graph
    random.seed(42)
    n = 30
    edges = set()
    for _ in range(60):
        u, v = random.sample(range(n), 2)
        edges.add((min(u, v), max(u, v)))
    write_test(base_dir, 20, *make_test(n, list(edges)))

    # 21: Bipartite with long augmenting path
    write_test(base_dir, 21, *make_test(8, [
        (0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7)
    ]))

    # 22: Blossom contraction required
    write_test(base_dir, 22, *make_test(7, [
        (0, 1), (1, 2), (2, 3), (3, 4), (4, 0),  # pentagon
        (0, 5), (2, 6)  # pendant edges
    ]))


if __name__ == "__main__":
    base = os.path.dirname(os.path.abspath(__file__))
    generate(base)
    print(f"Generated {len(os.listdir(os.path.join(base, 'inputs')))} Edmonds Blossom test cases")
