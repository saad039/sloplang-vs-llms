"""Generate Suffix Array test cases with expected outputs.

Uses Python built-in sorted() for SA, os.path.commonprefix for LCP,
and str.find() / 'in' operator for SEARCH/COUNT.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from common import ensure_dirs, write_test


def build_suffix_array(s):
    """Build suffix array and LCP array using Python built-ins."""
    if not s:
        return [], []
    n = len(s)
    sa = sorted(range(n), key=lambda i: s[i:])
    # Compute LCP using os.path.commonprefix on adjacent suffixes
    lcp = [0] * n
    for i in range(1, n):
        lcp[i] = len(os.path.commonprefix([s[sa[i - 1]:], s[sa[i]:]]))
    return sa, lcp


def make_test(s, queries):
    """Build input lines and compute expected output."""
    sa, lcp = build_suffix_array(s)
    input_lines = [f"BUILD {s}"] if s else ["BUILD"]
    output_lines = []

    if not s:
        output_lines.append("")  # blank line for empty SA
        output_lines.append("")  # blank line for empty LCP
    else:
        output_lines.append(" ".join(str(x) for x in sa))
        output_lines.append(" ".join(str(x) for x in lcp))

    for q in queries:
        input_lines.append(q)
        parts = q.split(maxsplit=1)
        cmd = parts[0]
        arg = parts[1].strip() if len(parts) > 1 else ""
        if cmd == "SEARCH":
            output_lines.append("TRUE" if (not arg or arg in s) else "FALSE")
        elif cmd == "COUNT":
            if not arg:
                output_lines.append(str(len(s)))
            elif not s:
                output_lines.append("0")
            else:
                count, start = 0, 0
                while True:
                    pos = s.find(arg, start)
                    if pos == -1:
                        break
                    count += 1
                    start = pos + 1
                output_lines.append(str(count))

    return input_lines, output_lines


def generate(base_dir):
    ensure_dirs(base_dir)

    # 01: Single character
    inp, out = make_test("a", ["SEARCH a", "COUNT a"])
    write_test(base_dir, 1, inp, out)

    # 02: Empty string
    inp, out = make_test("", ["SEARCH a"])
    write_test(base_dir, 2, inp, out)

    # 03: All same characters
    inp, out = make_test("aaaa", ["SEARCH a", "COUNT a", "COUNT aa"])
    write_test(base_dir, 3, inp, out)

    # 04: banana
    inp, out = make_test("banana", ["SEARCH ana", "COUNT ana", "SEARCH xyz"])
    write_test(base_dir, 4, inp, out)

    # 05: abcabc
    inp, out = make_test("abcabc", ["SEARCH abc", "COUNT abc"])
    write_test(base_dir, 5, inp, out)

    # 06: ababab
    inp, out = make_test("ababab", ["SEARCH ab", "COUNT ab", "COUNT aba"])
    write_test(base_dir, 6, inp, out)

    # 07: dcba (reverse sorted)
    inp, out = make_test("dcba", ["SEARCH a", "SEARCH e", "COUNT d"])
    write_test(base_dir, 7, inp, out)

    # 08: abcd (sorted)
    inp, out = make_test("abcd", ["SEARCH ab", "COUNT a"])
    write_test(base_dir, 8, inp, out)

    # 09: Palindrome
    inp, out = make_test("abacaba", ["SEARCH aba", "COUNT aba", "COUNT a"])
    write_test(base_dir, 9, inp, out)

    # 10: Long repeated
    inp, out = make_test("abcabcabcabc", ["SEARCH abcabc", "COUNT abc"])
    write_test(base_dir, 10, inp, out)

    # 11: aaaaab
    inp, out = make_test("aaaaab", ["SEARCH ab", "COUNT a", "SEARCH b"])
    write_test(base_dir, 11, inp, out)

    # 12: Search for full string
    inp, out = make_test("hello", ["SEARCH hello", "COUNT hello"])
    write_test(base_dir, 12, inp, out)

    # 13: Search for single char present
    inp, out = make_test("abcdef", ["SEARCH c"])
    write_test(base_dir, 13, inp, out)

    # 14: Search for single char absent
    inp, out = make_test("abcdef", ["SEARCH z"])
    write_test(base_dir, 14, inp, out)

    # 15: Overlapping occurrences
    inp, out = make_test("aaa", ["COUNT aa"])
    write_test(base_dir, 15, inp, out)

    # 16: Pattern longer than string
    inp, out = make_test("ab", ["SEARCH abcdef"])
    write_test(base_dir, 16, inp, out)

    # 17: Medium stress (1000 chars)
    s = "ab" * 500
    inp, out = make_test(s, ["SEARCH ab", "COUNT ab", "SEARCH ba", "COUNT ba"])
    write_test(base_dir, 17, inp, out)

    # 18: Empty pattern (represented as bare command with no argument)
    inp, out = make_test("abc", ["SEARCH", "COUNT"])
    write_test(base_dir, 18, inp, out)

    # 19: All distinct
    inp, out = make_test("abcdefghij", ["SEARCH abc", "COUNT a", "SEARCH ba"])
    write_test(base_dir, 19, inp, out)

    # 20: mississippi
    inp, out = make_test("mississippi", ["SEARCH issi", "COUNT ss", "COUNT issi", "SEARCH mississippi"])
    write_test(base_dir, 20, inp, out)


if __name__ == "__main__":
    base = os.path.dirname(os.path.abspath(__file__))
    generate(base)
    print(f"Generated {len(os.listdir(os.path.join(base, 'inputs')))} Suffix Array test cases")
