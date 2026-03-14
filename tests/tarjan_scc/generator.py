"""Generate Tarjan's SCC test cases with expected outputs using networkx."""

import os
import sys
import random

import networkx as nx

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from common import ensure_dirs, write_test


def compute_sccs_topo_order(n, edges):
    """Compute SCCs in topological order of condensation DAG.

    Returns SCCs as lists of sorted node lists, ordered so that
    sink SCCs (no outgoing edges in condensation) come first.

    Tie-breaking: when multiple SCCs are at the same topological level
    (no edge between them), sort by smallest node in the SCC.
    This ensures a unique canonical output.
    """
    if n == 0:
        return []

    G = nx.DiGraph()
    G.add_nodes_from(range(n))
    for u, v in edges:
        G.add_edge(u, v)

    # Get SCCs as sorted lists
    sccs_raw = list(nx.strongly_connected_components(G))
    sccs_sorted = [sorted(scc) for scc in sccs_raw]

    # Build condensation
    C = nx.condensation(G, scc=sccs_raw)

    # Use Kahn's algorithm with tie-breaking by smallest node in SCC
    in_degree = {n: 0 for n in C.nodes()}
    for u, v in C.edges():
        in_degree[v] += 1

    # Reverse topological: process sinks first (in_degree == 0 in reversed DAG)
    # We want: if SCC A -> SCC B, B appears before A (sinks first)
    # So reverse all edges, then do topo sort with tie-breaking
    C_rev = C.reverse()
    in_degree_rev = {n: 0 for n in C_rev.nodes()}
    for u, v in C_rev.edges():
        in_degree_rev[v] += 1

    import heapq
    # Priority: smallest first node in SCC
    heap = []
    for node_id in C_rev.nodes():
        if in_degree_rev[node_id] == 0:
            min_node = min(C.nodes[node_id]["members"])
            heapq.heappush(heap, (min_node, node_id))

    result = []
    while heap:
        _, node_id = heapq.heappop(heap)
        scc_nodes = sorted(C.nodes[node_id]["members"])
        result.append(scc_nodes)
        for neighbor in C_rev.successors(node_id):
            in_degree_rev[neighbor] -= 1
            if in_degree_rev[neighbor] == 0:
                min_node = min(C.nodes[neighbor]["members"])
                heapq.heappush(heap, (min_node, neighbor))

    return result


def make_test(n, edges):
    """Build input lines and compute expected output."""
    input_lines = [f"NODES {n}"]
    for u, v in edges:
        input_lines.append(f"EDGE {u} {v}")

    sccs = compute_sccs_topo_order(n, edges)
    output_lines = [" ".join(str(x) for x in scc) for scc in sccs]

    return input_lines, output_lines


def generate(base_dir):
    ensure_dirs(base_dir)

    # 01: Single node, no edges
    write_test(base_dir, 1, *make_test(1, []))

    # 02: Single node, self-loop
    write_test(base_dir, 2, *make_test(1, [(0, 0)]))

    # 03: Two nodes, no edges
    write_test(base_dir, 3, *make_test(2, []))

    # 04: Two nodes, one edge
    write_test(base_dir, 4, *make_test(2, [(0, 1)]))

    # 05: Two nodes, cycle
    write_test(base_dir, 5, *make_test(2, [(0, 1), (1, 0)]))

    # 06: Simple 3-node cycle
    write_test(base_dir, 6, *make_test(3, [(0, 1), (1, 2), (2, 0)]))

    # 07: Two separate 3-node cycles
    write_test(base_dir, 7, *make_test(6, [(0, 1), (1, 2), (2, 0), (3, 4), (4, 5), (5, 3)]))

    # 08: Two cycles connected by bridge
    write_test(base_dir, 8, *make_test(6, [
        (0, 1), (1, 2), (2, 0),  # cycle 1
        (3, 4), (4, 5), (5, 3),  # cycle 2
        (2, 3)                    # bridge
    ]))

    # 09: Linear chain
    write_test(base_dir, 9, *make_test(5, [(0, 1), (1, 2), (2, 3), (3, 4)]))

    # 10: Complete graph on 4 nodes
    edges = [(i, j) for i in range(4) for j in range(4) if i != j]
    write_test(base_dir, 10, *make_test(4, edges))

    # 11: All in one SCC (large cycle)
    n = 10
    edges = [(i, (i + 1) % n) for i in range(n)]
    write_test(base_dir, 11, *make_test(n, edges))

    # 12: DAG
    write_test(base_dir, 12, *make_test(5, [(0, 1), (0, 2), (1, 3), (2, 3), (3, 4)]))

    # 13: Nested cycles sharing nodes
    write_test(base_dir, 13, *make_test(4, [(0, 1), (1, 2), (2, 0), (1, 3), (3, 1)]))

    # 14: Self-loop + connections
    write_test(base_dir, 14, *make_test(3, [(0, 0), (0, 1), (1, 2)]))

    # 15: Disconnected graph
    write_test(base_dir, 15, *make_test(6, [(0, 1), (1, 0), (3, 4), (4, 3)]))

    # 16: Star outward
    write_test(base_dir, 16, *make_test(5, [(0, 1), (0, 2), (0, 3), (0, 4)]))

    # 17: Star inward
    write_test(base_dir, 17, *make_test(5, [(1, 0), (2, 0), (3, 0), (4, 0)]))

    # 18: Figure-8
    write_test(base_dir, 18, *make_test(5, [
        (0, 1), (1, 2), (2, 0),  # cycle 1 through node 0
        (0, 3), (3, 4), (4, 0)   # cycle 2 through node 0
    ]))

    # 19: 50 nodes, complex
    random.seed(42)
    n = 50
    edges = []
    # Create a few cycles
    for start in range(0, 30, 5):
        for i in range(5):
            edges.append((start + i, start + (i + 1) % 5))
    # Add some cross-edges
    for _ in range(20):
        edges.append((random.randint(0, n - 1), random.randint(0, n - 1)))
    write_test(base_dir, 19, *make_test(n, edges))

    # 20: Empty graph
    write_test(base_dir, 20, *make_test(0, []))


if __name__ == "__main__":
    base = os.path.dirname(os.path.abspath(__file__))
    generate(base)
    print(f"Generated {len(os.listdir(os.path.join(base, 'inputs')))} Tarjan SCC test cases")
