"""Shared utilities for test generators and validators."""

import os
import sys


def ensure_dirs(base_dir):
    """Create inputs/ and expected_outputs/ subdirs."""
    os.makedirs(os.path.join(base_dir, "inputs"), exist_ok=True)
    os.makedirs(os.path.join(base_dir, "expected_outputs"), exist_ok=True)


def write_test(base_dir, test_num, input_lines, output_lines):
    """Write a single test case's input and expected output files."""
    name = f"{test_num:02d}"
    inp_path = os.path.join(base_dir, "inputs", f"{name}.txt")
    out_path = os.path.join(base_dir, "expected_outputs", f"{name}.txt")
    with open(inp_path, "w") as f:
        f.write("\n".join(str(line) for line in input_lines) + "\n")
    with open(out_path, "w") as f:
        f.write("\n".join(str(line) for line in output_lines) + "\n")


def read_lines(path):
    """Read a file and return stripped non-empty lines, preserving blank lines for empty results."""
    with open(path) as f:
        return [line.rstrip("\n") for line in f.readlines()]


def validate_exact(expected_path, actual_path):
    """Exact line-by-line comparison. Returns (passed, message)."""
    expected = read_lines(expected_path)
    actual = read_lines(actual_path)
    if expected == actual:
        return True, "PASS"
    for i, (e, a) in enumerate(zip(expected, actual)):
        if e != a:
            return False, f"FAIL at line {i+1}: expected '{e}', got '{a}'"
    if len(expected) != len(actual):
        return False, f"FAIL: expected {len(expected)} lines, got {len(actual)}"
    return False, "FAIL: unknown mismatch"


def float_eq(a, b, eps=1e-6):
    """Compare two floats within epsilon."""
    return abs(a - b) < eps


def parse_actual_dir():
    """Parse optional --actual-dir CLI argument, defaulting to 'actual_outputs'."""
    import argparse
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--actual-dir", default="actual_outputs")
    args, _ = parser.parse_known_args()
    return args.actual_dir


def run_validator(algo_dir, validate_fn, actual_dir_name=None):
    """Generic validator runner. validate_fn(input_path, expected_path, actual_path) -> (bool, str)."""
    if actual_dir_name is None:
        actual_dir_name = "actual_outputs"
    actual_dir = os.path.join(algo_dir, actual_dir_name)
    expected_dir = os.path.join(algo_dir, "expected_outputs")
    input_dir = os.path.join(algo_dir, "inputs")

    print(f"  Using actual outputs dir: {actual_dir}")

    if not os.path.isdir(actual_dir):
        print(f"No {actual_dir_name}/ directory in {algo_dir}")
        return False

    all_passed = True
    test_files = sorted(f for f in os.listdir(expected_dir) if f.endswith(".txt"))
    for fname in test_files:
        exp_path = os.path.join(expected_dir, fname)
        act_path = os.path.join(actual_dir, fname)
        inp_path = os.path.join(input_dir, fname)
        if not os.path.exists(act_path):
            print(f"  {fname}: SKIP (no actual output)")
            continue
        passed, msg = validate_fn(inp_path, exp_path, act_path)
        status = "PASS" if passed else "FAIL"
        print(f"  {fname}: {status} — {msg}")
        if not passed:
            all_passed = False
    return all_passed
