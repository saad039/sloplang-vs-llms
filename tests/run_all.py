"""Run all validators and report results."""

import argparse
import os
import sys
import subprocess

ALGO_DIRS = [
    "union_find",
    "suffix_array",
    "tarjan_scc",
    "red_black_tree",
    "b_tree",
    "astar",
    "delaunay",
    "edmonds_blossom",
    "ukkonen_suffix_tree",
]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--actual-dir", default="actual_outputs",
                        help="Name of the actual outputs subdirectory (default: actual_outputs)")
    args = parser.parse_args()
    actual_dir_name = args.actual_dir

    tests_dir = os.path.dirname(os.path.abspath(__file__))
    print(f"Using actual outputs dir: {actual_dir_name}")
    results = {}

    for algo in ALGO_DIRS:
        algo_dir = os.path.join(tests_dir, algo)
        validator = os.path.join(algo_dir, "validator.py")
        actual_dir = os.path.join(algo_dir, actual_dir_name)

        if not os.path.isdir(actual_dir):
            results[algo] = f"SKIP (no {actual_dir_name}/)"
            continue

        if not os.path.isfile(validator):
            results[algo] = "SKIP (no validator.py)"
            continue

        try:
            result = subprocess.run(
                [sys.executable, validator, "--actual-dir", actual_dir_name],
                capture_output=True, text=True, cwd=algo_dir
            )
            if result.returncode == 0:
                results[algo] = "PASS"
            else:
                results[algo] = "FAIL"
                print(result.stdout)
                if result.stderr:
                    print(result.stderr, file=sys.stderr)
        except Exception as e:
            results[algo] = f"ERROR ({e})"

    print("\n" + "=" * 50)
    print("SUMMARY")
    print("=" * 50)
    all_pass = True
    for algo, status in results.items():
        icon = "+" if status == "PASS" else ("-" if "SKIP" in status else "X")
        print(f"  [{icon}] {algo}: {status}")
        if status == "FAIL":
            all_pass = False

    passed = sum(1 for s in results.values() if s == "PASS")
    skipped = sum(1 for s in results.values() if "SKIP" in s)
    failed = sum(1 for s in results.values() if s == "FAIL")
    print(f"\n{passed} passed, {failed} failed, {skipped} skipped")
    sys.exit(0 if all_pass else 1)


if __name__ == "__main__":
    main()
