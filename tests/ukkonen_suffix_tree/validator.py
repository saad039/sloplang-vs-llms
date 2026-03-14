"""Validator for Ukkonen's Suffix Tree — exact validation with tie-breaking."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from common import validate_exact, run_validator, parse_actual_dir


def validate(input_path, expected_path, actual_path):
    return validate_exact(expected_path, actual_path)


if __name__ == "__main__":
    algo_dir = os.path.dirname(os.path.abspath(__file__))
    actual_dir_name = parse_actual_dir()
    print("Ukkonen Suffix Tree Validation:")
    passed = run_validator(algo_dir, validate, actual_dir_name=actual_dir_name)
    sys.exit(0 if passed else 1)
