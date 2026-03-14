"""Generate Ukkonen's Suffix Tree test cases with expected outputs.

Uses suffix_trees.STree for SEARCH, COUNT, and LCS.
Uses suffix array + os.path.commonprefix for LRS with tie-breaking.
"""

import os
import sys
import random

from suffix_trees import STree

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from common import ensure_dirs, write_test


def search(s, pattern):
    """Check if pattern is a substring using STree."""
    if not pattern:
        return True
    if not s:
        return False
    st = STree.STree(s)
    return st.find(pattern) != -1


def count_occurrences(s, pattern):
    """Count overlapping occurrences using STree.find_all."""
    if not pattern:
        return len(s)
    if not s:
        return 0
    st = STree.STree(s)
    return len(st.find_all(pattern))


def longest_repeated_substring(s):
    """Find LRS using suffix array + os.path.commonprefix.

    Builds SA with sorted(), computes LCP with os.path.commonprefix,
    then finds the max LCP value. Lexicographically smallest if tied.
    """
    if len(s) <= 1:
        return ""
    n = len(s)
    sa = sorted(range(n), key=lambda i: s[i:])
    max_lcp = 0
    candidates = []
    for i in range(1, n):
        lcp_len = len(os.path.commonprefix([s[sa[i - 1]:], s[sa[i]:]]))
        if lcp_len > max_lcp:
            max_lcp = lcp_len
            candidates = [s[sa[i]:sa[i] + lcp_len]]
        elif lcp_len == max_lcp and lcp_len > 0:
            candidates.append(s[sa[i]:sa[i] + lcp_len])
    if not candidates:
        return ""
    return min(set(candidates))


def longest_common_substring(s1, s2):
    """Find LCS using STree generalized suffix tree.

    Uses STree.lcs() for the length, then finds all common substrings
    of that length for lexicographic tie-breaking.
    """
    if not s1 or not s2:
        return ""
    st = STree.STree([s1, s2])
    lcs_result = st.lcs()
    if not lcs_result:
        return ""
    lcs_len = len(lcs_result)
    # Find all common substrings of this length for tie-breaking
    subs1 = {s1[i:i + lcs_len] for i in range(len(s1) - lcs_len + 1)}
    candidates = set()
    for j in range(len(s2) - lcs_len + 1):
        sub = s2[j:j + lcs_len]
        if sub in subs1:
            candidates.add(sub)
    return min(candidates) if candidates else lcs_result


def make_test(s, queries):
    """Build input/output lines."""
    input_lines = [f"BUILD {s}"] if s else ["BUILD"]
    output_lines = []

    for q in queries:
        input_lines.append(q)
        parts = q.split(maxsplit=1)
        cmd = parts[0]
        arg = parts[1].strip() if len(parts) > 1 else ""

        if cmd == "SEARCH":
            output_lines.append("TRUE" if search(s, arg) else "FALSE")
        elif cmd == "COUNT":
            output_lines.append(str(count_occurrences(s, arg)))
        elif cmd == "LRS":
            result = longest_repeated_substring(s)
            output_lines.append(result if result else "")
        elif cmd == "LCS":
            result = longest_common_substring(s, arg)
            output_lines.append(result if result else "")

    return input_lines, output_lines


def generate(base_dir):
    ensure_dirs(base_dir)

    # 01: Single char
    write_test(base_dir, 1, *make_test("a", ["SEARCH a", "COUNT a", "LRS"]))

    # 02: Empty string
    write_test(base_dir, 2, *make_test("", ["SEARCH a", "LRS"]))

    # 03: aaa (all same)
    write_test(base_dir, 3, *make_test("aaa", ["COUNT a", "COUNT aa", "LRS"]))

    # 04: abc (all distinct)
    write_test(base_dir, 4, *make_test("abc", ["SEARCH a", "SEARCH d", "LRS"]))

    # 05: banana
    write_test(base_dir, 5, *make_test("banana", [
        "SEARCH ana", "SEARCH ban", "SEARCH xyz",
        "COUNT an", "COUNT a", "LRS"
    ]))

    # 06: abcabc
    write_test(base_dir, 6, *make_test("abcabc", [
        "SEARCH abc", "COUNT abc", "LRS"
    ]))

    # 07: Search for full string
    write_test(base_dir, 7, *make_test("hello", ["SEARCH hello"]))

    # 08: Search for empty pattern (bare SEARCH with no argument)
    write_test(base_dir, 8, *make_test("abc", ["SEARCH"]))

    # 09: Pattern longer than string
    write_test(base_dir, 9, *make_test("ab", ["SEARCH abcdef"]))

    # 10: COUNT single char
    write_test(base_dir, 10, *make_test("aabaa", ["COUNT a", "COUNT b", "COUNT aa"]))

    # 11: COUNT pattern not present
    write_test(base_dir, 11, *make_test("abcdef", ["COUNT xyz"]))

    # 12: COUNT overlapping
    write_test(base_dir, 12, *make_test("aaaa", ["COUNT aa", "COUNT aaa"]))

    # 13: LRS on palindrome
    write_test(base_dir, 13, *make_test("abacaba", ["LRS"]))

    # 14: LRS on mississippi
    write_test(base_dir, 14, *make_test("mississippi", ["LRS"]))

    # 15: LCS basic
    write_test(base_dir, 15, *make_test("abcdef", ["LCS xyzabc"]))

    # 16: LCS identical strings
    write_test(base_dir, 16, *make_test("hello", ["LCS hello"]))

    # 17: LCS disjoint
    write_test(base_dir, 17, *make_test("abc", ["LCS xyz"]))

    # 18: LCS single char overlap
    write_test(base_dir, 18, *make_test("abcx", ["LCS xdef"]))

    # 19: LCS with overlapping patterns
    write_test(base_dir, 19, *make_test("abababab", ["LCS babababa"]))

    # 20: Medium stress
    s = "ab" * 250
    write_test(base_dir, 20, *make_test(s, [
        "SEARCH abab", "COUNT ab", "LRS"
    ]))

    # 21: Edge transitions
    write_test(base_dir, 21, *make_test("aab", ["SEARCH ab", "SEARCH aa", "SEARCH aab"]))

    # 22: Multiple LRS candidates same length
    write_test(base_dir, 22, *make_test("cdXabXcdYabY", ["LRS"]))

    # 23: Multiple LCS candidates same length
    write_test(base_dir, 23, *make_test("xyzabc", ["LCS abcxyz"]))

    # 24: LCS with empty string (bare LCS with no argument)
    write_test(base_dir, 24, *make_test("abc", ["LCS"]))


if __name__ == "__main__":
    base = os.path.dirname(os.path.abspath(__file__))
    generate(base)
    print(f"Generated {len(os.listdir(os.path.join(base, 'inputs')))} Ukkonen Suffix Tree test cases")
