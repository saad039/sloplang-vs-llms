"""Generate Red-Black Tree test cases with expected outputs.

Uses sortedcontainers.SortedList as reference for correctness of
observable behavior (SEARCH, INORDER). Does not validate tree structure.
"""

import os
import sys
import random

from sortedcontainers import SortedList

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from common import ensure_dirs, write_test


def run_ops(ops):
    """Execute operations on SortedList and return output lines."""
    sl = SortedList()
    output = []
    for op in ops:
        parts = op.split()
        cmd = parts[0]
        if cmd == "INSERT":
            val = int(parts[1])
            if val not in sl:
                sl.add(val)
        elif cmd == "DELETE":
            val = int(parts[1])
            if val in sl:
                sl.remove(val)
        elif cmd == "SEARCH":
            val = int(parts[1])
            output.append("TRUE" if val in sl else "FALSE")
        elif cmd == "INORDER":
            if len(sl) == 0:
                output.append("")
            else:
                output.append(" ".join(str(x) for x in sl))
    return output


def generate(base_dir):
    ensure_dirs(base_dir)

    # 01: Insert single element
    ops = ["INSERT 10", "SEARCH 10", "INORDER"]
    write_test(base_dir, 1, ops, run_ops(ops))

    # 02: Insert 3 ascending
    ops = ["INSERT 10", "INSERT 20", "INSERT 30", "INORDER"]
    write_test(base_dir, 2, ops, run_ops(ops))

    # 03: Insert 3 descending
    ops = ["INSERT 30", "INSERT 20", "INSERT 10", "INORDER"]
    write_test(base_dir, 3, ops, run_ops(ops))

    # 04: Uncle-is-red recolor (insert 10,20,5,3 — inserting 3 triggers recolor)
    ops = ["INSERT 10", "INSERT 20", "INSERT 5", "INSERT 3", "INORDER"]
    write_test(base_dir, 4, ops, run_ops(ops))

    # 05: Triangle case (insert 10,20,15 — right-left)
    ops = ["INSERT 10", "INSERT 20", "INSERT 15", "INORDER"]
    write_test(base_dir, 5, ops, run_ops(ops))

    # 06: Line case (insert 10,5,3 — right rotation)
    ops = ["INSERT 10", "INSERT 5", "INSERT 3", "INORDER"]
    write_test(base_dir, 6, ops, run_ops(ops))

    # 07: Delete red leaf
    ops = ["INSERT 10", "INSERT 5", "INSERT 20", "INSERT 15", "DELETE 15", "INORDER"]
    write_test(base_dir, 7, ops, run_ops(ops))

    # 08: Delete black leaf (sibling red) — build specific tree
    ops = ["INSERT 10", "INSERT 5", "INSERT 20", "INSERT 3", "INSERT 7",
           "INSERT 15", "INSERT 25", "DELETE 15", "DELETE 25", "DELETE 20",
           "INORDER"]
    write_test(base_dir, 8, ops, run_ops(ops))

    # 09: Delete black leaf (sibling black, both children black)
    ops = ["INSERT 10", "INSERT 5", "INSERT 15", "DELETE 15", "INORDER"]
    write_test(base_dir, 9, ops, run_ops(ops))

    # 10: Delete black leaf (far child red)
    ops = ["INSERT 20", "INSERT 10", "INSERT 30", "INSERT 5", "INSERT 15",
           "INSERT 25", "INSERT 35", "DELETE 5", "INORDER"]
    write_test(base_dir, 10, ops, run_ops(ops))

    # 11: Delete black leaf (near child red → far child red)
    ops = ["INSERT 20", "INSERT 10", "INSERT 30", "INSERT 5", "INSERT 15",
           "INSERT 25", "INSERT 35", "INSERT 12", "DELETE 5", "INORDER"]
    write_test(base_dir, 11, ops, run_ops(ops))

    # 12: Delete root of 1-element tree
    ops = ["INSERT 42", "DELETE 42", "INORDER"]
    write_test(base_dir, 12, ops, run_ops(ops))

    # 13: Delete node with two children
    ops = ["INSERT 20", "INSERT 10", "INSERT 30", "INSERT 5", "INSERT 15",
           "DELETE 10", "INORDER"]
    write_test(base_dir, 13, ops, run_ops(ops))

    # 14: Insert + delete all
    ops = ["INSERT 1", "INSERT 2", "INSERT 3", "INSERT 4", "INSERT 5",
           "DELETE 1", "DELETE 2", "DELETE 3", "DELETE 4", "DELETE 5", "INORDER"]
    write_test(base_dir, 14, ops, run_ops(ops))

    # 15: Insert 100 random, delete 50
    random.seed(42)
    vals = random.sample(range(1, 1000), 100)
    ops = [f"INSERT {v}" for v in vals]
    to_delete = random.sample(vals, 50)
    ops += [f"DELETE {v}" for v in to_delete]
    ops.append("INORDER")
    write_test(base_dir, 15, ops, run_ops(ops))

    # 16: Insert duplicates (treated as no-op)
    ops = ["INSERT 5", "INSERT 5", "INSERT 5", "INORDER", "SEARCH 5"]
    write_test(base_dir, 16, ops, run_ops(ops))

    # 17: Search on empty tree
    ops = ["SEARCH 10"]
    write_test(base_dir, 17, ops, run_ops(ops))

    # 18: Delete from empty tree
    ops = ["DELETE 10", "INORDER"]
    write_test(base_dir, 18, ops, run_ops(ops))

    # 19: Delete non-existent key
    ops = ["INSERT 10", "INSERT 20", "DELETE 15", "INORDER"]
    write_test(base_dir, 19, ops, run_ops(ops))

    # 20: Interleaved operations
    ops = [
        "INSERT 50", "INSERT 25", "INSERT 75", "SEARCH 25",
        "DELETE 25", "SEARCH 25", "INSERT 30", "INORDER",
        "INSERT 10", "DELETE 50", "INORDER",
        "INSERT 60", "INSERT 80", "SEARCH 80", "DELETE 60",
        "INORDER"
    ]
    write_test(base_dir, 20, ops, run_ops(ops))


if __name__ == "__main__":
    base = os.path.dirname(os.path.abspath(__file__))
    generate(base)
    print(f"Generated {len(os.listdir(os.path.join(base, 'inputs')))} Red-Black Tree test cases")
