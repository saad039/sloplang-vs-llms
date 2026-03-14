"""Generate B-Tree test cases with expected outputs.

Uses SortedList for reference observable behavior.
The B-Tree order is included in the input for the Sloplang implementation.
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
        if cmd == "ORDER":
            continue  # metadata, not an operation
        elif cmd == "INSERT":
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

    # 01: Insert single element (order 2)
    ops = ["ORDER 2", "INSERT 10", "SEARCH 10", "INORDER"]
    write_test(base_dir, 1, ops, run_ops(ops))

    # 02: Fill root (2t-1 = 3 keys for t=2)
    ops = ["ORDER 2", "INSERT 10", "INSERT 20", "INSERT 30", "INORDER"]
    write_test(base_dir, 2, ops, run_ops(ops))

    # 03: Trigger root split (2t = 4 keys for t=2)
    ops = ["ORDER 2", "INSERT 10", "INSERT 20", "INSERT 30", "INSERT 40", "INORDER"]
    write_test(base_dir, 3, ops, run_ops(ops))

    # 04: Root split for t=3 (2t = 6 keys)
    ops = ["ORDER 3"] + [f"INSERT {i*10}" for i in range(1, 7)] + ["INORDER"]
    write_test(base_dir, 4, ops, run_ops(ops))

    # 05: Sequential ascending (cascading splits, t=2)
    ops = ["ORDER 2"] + [f"INSERT {i}" for i in range(1, 21)] + ["INORDER"]
    write_test(base_dir, 5, ops, run_ops(ops))

    # 06: Sequential descending (cascading splits, t=2)
    ops = ["ORDER 2"] + [f"INSERT {i}" for i in range(20, 0, -1)] + ["INORDER"]
    write_test(base_dir, 6, ops, run_ops(ops))

    # 07: Delete from leaf (no underflow)
    ops = ["ORDER 2", "INSERT 10", "INSERT 20", "INSERT 30", "INSERT 5",
           "INSERT 15", "DELETE 5", "INORDER"]
    write_test(base_dir, 7, ops, run_ops(ops))

    # 08: Delete causing underflow, borrow from left
    ops = ["ORDER 2"] + [f"INSERT {i*10}" for i in range(1, 8)]
    ops += ["DELETE 70", "DELETE 60", "INORDER"]
    write_test(base_dir, 8, ops, run_ops(ops))

    # 09: Delete causing underflow, borrow from right
    ops = ["ORDER 2"] + [f"INSERT {i*10}" for i in range(1, 8)]
    ops += ["DELETE 10", "DELETE 20", "INORDER"]
    write_test(base_dir, 9, ops, run_ops(ops))

    # 10: Delete causing merge
    ops = ["ORDER 2", "INSERT 10", "INSERT 20", "INSERT 30", "INSERT 40",
           "DELETE 40", "DELETE 30", "INORDER"]
    write_test(base_dir, 10, ops, run_ops(ops))

    # 11: Cascading merge to root
    ops = ["ORDER 2"] + [f"INSERT {i*10}" for i in range(1, 12)]
    ops += [f"DELETE {i*10}" for i in range(7, 12)]
    ops += ["INORDER"]
    write_test(base_dir, 11, ops, run_ops(ops))

    # 12: Delete from internal node (predecessor)
    ops = ["ORDER 2"] + [f"INSERT {i*10}" for i in range(1, 8)]
    ops += ["DELETE 40", "INORDER"]
    write_test(base_dir, 12, ops, run_ops(ops))

    # 13: Delete from internal node (successor)
    ops = ["ORDER 2"] + [f"INSERT {i*10}" for i in [4, 2, 6, 1, 3, 5, 7]]
    ops += ["DELETE 20", "INORDER"]
    write_test(base_dir, 13, ops, run_ops(ops))

    # 14: Delete internal, predecessor child has exactly t-1 keys
    ops = ["ORDER 2"] + [f"INSERT {i}" for i in [10, 20, 30, 40, 50]]
    ops += ["DELETE 50", "DELETE 30", "INORDER"]
    write_test(base_dir, 14, ops, run_ops(ops))

    # 15: Search in empty tree (order 3)
    ops = ["ORDER 3", "SEARCH 10"]
    write_test(base_dir, 15, ops, run_ops(ops))

    # 16: Delete from empty tree
    ops = ["ORDER 3", "DELETE 10", "INORDER"]
    write_test(base_dir, 16, ops, run_ops(ops))

    # 17: Delete non-existent key
    ops = ["ORDER 2", "INSERT 10", "INSERT 20", "DELETE 15", "INORDER"]
    write_test(base_dir, 17, ops, run_ops(ops))

    # 18: Insert and delete all
    ops = ["ORDER 2", "INSERT 10", "INSERT 20", "INSERT 30",
           "DELETE 10", "DELETE 20", "DELETE 30", "INORDER"]
    write_test(base_dir, 18, ops, run_ops(ops))

    # 19: Large order t=50, insert 200, delete 100
    random.seed(42)
    vals = random.sample(range(1, 2000), 200)
    ops = ["ORDER 50"] + [f"INSERT {v}" for v in vals]
    to_delete = random.sample(vals, 100)
    ops += [f"DELETE {v}" for v in to_delete]
    ops += ["INORDER"]
    write_test(base_dir, 19, ops, run_ops(ops))

    # 20: Interleaved (order 3)
    ops = ["ORDER 3", "INSERT 50", "INSERT 25", "INSERT 75", "SEARCH 25",
           "DELETE 25", "SEARCH 25", "INSERT 30", "INORDER",
           "INSERT 10", "DELETE 50", "INORDER"]
    write_test(base_dir, 20, ops, run_ops(ops))

    # 21: Duplicate keys
    ops = ["ORDER 2", "INSERT 10", "INSERT 10", "INSERT 10", "INORDER"]
    write_test(base_dir, 21, ops, run_ops(ops))

    # 22: All ops on order 2
    ops = ["ORDER 2"] + [f"INSERT {i}" for i in [5, 3, 7, 1, 4, 6, 8, 2]]
    ops += ["SEARCH 4", "SEARCH 9", "DELETE 3", "DELETE 7", "INORDER",
            "INSERT 9", "DELETE 1", "INORDER"]
    write_test(base_dir, 22, ops, run_ops(ops))


if __name__ == "__main__":
    base = os.path.dirname(os.path.abspath(__file__))
    generate(base)
    print(f"Generated {len(os.listdir(os.path.join(base, 'inputs')))} B-Tree test cases")
