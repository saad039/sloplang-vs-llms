"""Validator for Red-Black Tree — semantic validation.

Replays operations and checks SEARCH/INORDER correctness.
Does not compare tree structure.
"""

import os
import sys

from sortedcontainers import SortedList

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from common import read_lines, run_validator, parse_actual_dir


def validate(input_path, expected_path, actual_path):
    """Semantic validation: replay ops, compare observable output."""
    input_lines = read_lines(input_path)
    actual_lines = read_lines(actual_path)

    sl = SortedList()
    expected = []

    for line in input_lines:
        parts = line.split()
        if not parts:
            continue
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
            expected.append("TRUE" if val in sl else "FALSE")
        elif cmd == "INORDER":
            if len(sl) == 0:
                expected.append("")
            else:
                expected.append(" ".join(str(x) for x in sl))

    if len(expected) != len(actual_lines):
        return False, f"Expected {len(expected)} output lines, got {len(actual_lines)}"

    for i, (exp, act) in enumerate(zip(expected, actual_lines)):
        if exp != act:
            return False, f"Line {i+1}: expected '{exp}', got '{act}'"

    return True, "PASS"


if __name__ == "__main__":
    algo_dir = os.path.dirname(os.path.abspath(__file__))
    actual_dir_name = parse_actual_dir()
    print("Red-Black Tree Validation:")
    passed = run_validator(algo_dir, validate, actual_dir_name=actual_dir_name)
    sys.exit(0 if passed else 1)
