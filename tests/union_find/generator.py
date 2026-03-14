"""Generate Union-Find test cases with expected outputs using networkx."""

import os
import sys
import random

from networkx.utils.union_find import UnionFind

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from common import ensure_dirs, write_test


def run_ops(n, ops):
    """Execute operations using networkx UnionFind and return output lines."""
    uf = UnionFind(range(n))
    output = []
    for op in ops:
        parts = op.split()
        cmd = parts[0]
        if cmd == "UNION":
            x, y = int(parts[1]), int(parts[2])
            if x < 0 or x >= n or y < 0 or y >= n:
                output.append("ERROR")
            else:
                uf.union(x, y)
        elif cmd == "CONNECTED":
            x, y = int(parts[1]), int(parts[2])
            if x < 0 or x >= n or y < 0 or y >= n:
                output.append("ERROR")
            else:
                output.append("TRUE" if uf[x] == uf[y] else "FALSE")
        elif cmd == "COUNT":
            output.append(str(len(list(uf.to_sets()))))
    return output


def generate(base_dir):
    ensure_dirs(base_dir)

    # 01: 1 element, COUNT
    write_test(base_dir, 1, ["ELEMENTS 1", "COUNT"], run_ops(1, ["COUNT"]))

    # 02: 2 elements, no union, CONNECTED
    write_test(base_dir, 2, ["ELEMENTS 2", "CONNECTED 0 1"], run_ops(2, ["CONNECTED 0 1"]))

    # 03: 2 elements, union, CONNECTED
    ops = ["UNION 0 1", "CONNECTED 0 1"]
    write_test(base_dir, 3, ["ELEMENTS 2"] + ops, run_ops(2, ops))

    # 04: Union same element with itself
    ops = ["UNION 0 0", "COUNT"]
    write_test(base_dir, 4, ["ELEMENTS 3"] + ops, run_ops(3, ops))

    # 05: Union already-connected elements
    ops = ["UNION 0 1", "UNION 0 1", "COUNT"]
    write_test(base_dir, 5, ["ELEMENTS 3"] + ops, run_ops(3, ops))

    # 06: Chain unions, transitive
    ops = ["UNION 0 1", "UNION 1 2", "UNION 2 3", "CONNECTED 0 3"]
    write_test(base_dir, 6, ["ELEMENTS 5"] + ops, run_ops(5, ops))

    # 07: Two separate components, cross-check
    ops = ["UNION 0 1", "UNION 2 3", "CONNECTED 0 3"]
    write_test(base_dir, 7, ["ELEMENTS 4"] + ops, run_ops(4, ops))

    # 08: Merge two components, recheck
    ops = ["UNION 0 1", "UNION 2 3", "CONNECTED 0 3", "UNION 1 2", "CONNECTED 0 3"]
    write_test(base_dir, 8, ["ELEMENTS 4"] + ops, run_ops(4, ops))

    # 09: Union all into one set
    ops = [f"UNION {i} {i+1}" for i in range(9)] + ["COUNT"]
    write_test(base_dir, 9, ["ELEMENTS 10"] + ops, run_ops(10, ops))

    # 10: Interleaved UNION and COUNT
    ops = ["UNION 0 1", "COUNT", "UNION 2 3", "COUNT", "UNION 0 2", "COUNT"]
    write_test(base_dir, 10, ["ELEMENTS 5"] + ops, run_ops(5, ops))

    # 11: 0 elements
    write_test(base_dir, 11, ["ELEMENTS 0", "COUNT"], run_ops(0, ["COUNT"]))

    # 12: Large linear chain (100 elements)
    n = 100
    ops = [f"UNION {i} {i+1}" for i in range(n - 1)]
    ops += ["CONNECTED 0 99", "COUNT"]
    write_test(base_dir, 12, [f"ELEMENTS {n}"] + ops, run_ops(n, ops))

    # 13: Star pattern
    n = 100
    ops = [f"UNION 0 {i}" for i in range(1, n)]
    ops += ["CONNECTED 1 99", "COUNT"]
    write_test(base_dir, 13, [f"ELEMENTS {n}"] + ops, run_ops(n, ops))

    # 14: Two large components merged
    n = 20
    ops = [f"UNION {i} {i+1}" for i in range(9)]
    ops += [f"UNION {i} {i+1}" for i in range(10, 19)]
    ops += ["COUNT", "UNION 9 10", "COUNT"]
    write_test(base_dir, 14, [f"ELEMENTS {n}"] + ops, run_ops(n, ops))

    # 15: CONNECTED and UNION on out-of-range element
    ops = ["CONNECTED 0 10", "UNION 0 10", "COUNT"]
    write_test(base_dir, 15, ["ELEMENTS 5"] + ops, run_ops(5, ops))

    # 16: Alternating union pattern
    ops = ["UNION 0 1", "UNION 2 3", "UNION 4 5", "UNION 1 3", "UNION 5 0",
           "CONNECTED 0 4", "CONNECTED 2 5", "COUNT"]
    write_test(base_dir, 16, ["ELEMENTS 7"] + ops, run_ops(7, ops))

    # 17: 1000 elements, random unions and queries
    random.seed(42)
    n = 1000
    ops = [f"UNION {random.randint(0, n-1)} {random.randint(0, n-1)}" for _ in range(500)]
    ops += [f"CONNECTED {random.randint(0, n-1)} {random.randint(0, n-1)}" for _ in range(200)]
    ops += ["COUNT"]
    write_test(base_dir, 17, [f"ELEMENTS {n}"] + ops, run_ops(n, ops))

    # 18: All CONNECTED queries before any UNION
    ops = [f"CONNECTED {i} {i+1}" for i in range(5)]
    write_test(base_dir, 18, ["ELEMENTS 6"] + ops, run_ops(6, ops))

    # 19: COUNT after every single UNION
    n = 10
    ops = []
    for i in range(n - 1):
        ops.append(f"UNION {i} {i+1}")
        ops.append("COUNT")
    write_test(base_dir, 19, [f"ELEMENTS {n}"] + ops, run_ops(n, ops))

    # 20: Repeated union of same pair
    ops = ["UNION 0 1"] * 10 + ["COUNT", "CONNECTED 0 1"]
    write_test(base_dir, 20, ["ELEMENTS 5"] + ops, run_ops(5, ops))


if __name__ == "__main__":
    base = os.path.dirname(os.path.abspath(__file__))
    generate(base)
    print(f"Generated {len(os.listdir(os.path.join(base, 'inputs')))} Union-Find test cases")
