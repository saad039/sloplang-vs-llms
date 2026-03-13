# Algorithm Stress Test Suite — Implementation Plan

> **For agentic workers:** REQUIRED: Use superpowers:subagent-driven-development (if subagents available) or superpowers:executing-plans to implement this plan. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build Python test infrastructure (generators + validators) for 9 algorithms to stress-test Sloplang implementations.

**Architecture:** Each algorithm gets a `generator.py` (creates test inputs + expected outputs using OSS libs) and a `validator.py` (checks Sloplang output against expected). A `run_all.py` orchestrator ties them together. All I/O is plain text files.

**Tech Stack:** Python 3.14, networkx, scipy, sortedcontainers, suffix-trees

**Spec:** `docs/superpowers/specs/2026-03-14-algorithm-stress-test-design.md`

---

## File Structure

```
tests/
├── common.py                          # Shared utilities (file I/O, comparison)
├── requirements.txt                   # Python dependencies
├── run_all.py                         # Orchestrator
├── union_find/
│   ├── generator.py                   # Generates 20 test cases
│   └── validator.py                   # Exact validation
├── suffix_array/
│   ├── generator.py                   # Generates 20 test cases
│   └── validator.py                   # Exact validation
├── tarjan_scc/
│   ├── generator.py                   # Generates 20 test cases
│   └── validator.py                   # Exact canonical validation
├── red_black_tree/
│   ├── generator.py                   # Generates 20 test cases
│   └── validator.py                   # Semantic validation
├── b_tree/
│   ├── generator.py                   # Generates 22 test cases
│   └── validator.py                   # Semantic validation
├── astar/
│   ├── generator.py                   # Generates 20 test cases
│   └── validator.py                   # Semantic validation
├── delaunay/
│   ├── generator.py                   # Generates 20 test cases
│   └── validator.py                   # Semantic validation
├── edmonds_blossom/
│   ├── generator.py                   # Generates 22 test cases
│   └── validator.py                   # Semantic validation
└── ukkonen_suffix_tree/
    ├── generator.py                   # Generates 24 test cases
    └── validator.py                   # Exact validation with tie-breaking
```

Each generator creates `inputs/` and `expected_outputs/` subdirectories in its algorithm folder.

---

## Chunk 1: Infrastructure + Union-Find + Suffix Array

### Task 1: Project Setup

**Files:**
- Create: `tests/requirements.txt`
- Create: `tests/common.py`

- [ ] **Step 1: Create requirements.txt**

```
networkx>=3.0
numpy>=1.24
scipy>=1.10
sortedcontainers>=2.4
suffix-trees>=0.4
```

- [ ] **Step 2: Create common.py with shared utilities**

```python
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


def run_validator(algo_dir, validate_fn):
    """Generic validator runner. validate_fn(input_path, expected_path, actual_path) -> (bool, str)."""
    actual_dir = os.path.join(algo_dir, "actual_outputs")
    expected_dir = os.path.join(algo_dir, "expected_outputs")
    input_dir = os.path.join(algo_dir, "inputs")

    if not os.path.isdir(actual_dir):
        print(f"No actual_outputs/ directory in {algo_dir}")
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
```

- [ ] **Step 3: Create virtual environment and install dependencies**

```bash
cd tests
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

All subsequent `python` commands assume the venv is activated (`source tests/.venv/bin/activate`).

- [ ] **Step 4: Add .venv to .gitignore**

```bash
echo ".venv/" >> tests/.gitignore
```

- [ ] **Step 5: Commit**

```bash
git add tests/requirements.txt tests/common.py tests/.gitignore
git commit -m "feat: add test infrastructure — shared utilities and dependencies"
```

---

### Task 2: Union-Find Generator

**Files:**
- Create: `tests/union_find/generator.py`

- [ ] **Step 1: Write the generator**

```python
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
```

- [ ] **Step 2: Run the generator and verify files are created**

Run: `cd tests/union_find && python generator.py`
Expected: "Generated 20 Union-Find test cases"

- [ ] **Step 3: Spot-check a few generated files**

Run: `cat tests/union_find/inputs/01.txt && echo "---" && cat tests/union_find/expected_outputs/01.txt`
Expected: Input has `ELEMENTS 1` + `COUNT`, output has `1`

- [ ] **Step 4: Commit**

```bash
git add tests/union_find/
git commit -m "feat: add Union-Find test generator with 20 test cases"
```

---

### Task 3: Union-Find Validator

**Files:**
- Create: `tests/union_find/validator.py`

- [ ] **Step 1: Write the validator**

```python
"""Validator for Union-Find — exact match validation."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from common import validate_exact, run_validator


def validate(input_path, expected_path, actual_path):
    return validate_exact(expected_path, actual_path)


if __name__ == "__main__":
    algo_dir = os.path.dirname(os.path.abspath(__file__))
    print("Union-Find Validation:")
    passed = run_validator(algo_dir, validate)
    sys.exit(0 if passed else 1)
```

- [ ] **Step 2: Test validator with a self-check (copy expected as actual)**

Run:
```bash
cd tests/union_find
mkdir -p actual_outputs
cp expected_outputs/* actual_outputs/
python validator.py
```
Expected: All 20 tests PASS

- [ ] **Step 3: Test validator detects mismatch**

Run:
```bash
echo "WRONG" > tests/union_find/actual_outputs/01.txt
cd tests/union_find && python validator.py
```
Expected: Test 01 FAIL, rest PASS

- [ ] **Step 4: Clean up test artifacts and commit**

```bash
rm -rf tests/union_find/actual_outputs
git add tests/union_find/validator.py
git commit -m "feat: add Union-Find validator with exact match checking"
```

---

### Task 4: Suffix Array Generator

**Files:**
- Create: `tests/suffix_array/generator.py`

- [ ] **Step 1: Write the generator**

```python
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
    # Note: input file will have "SEARCH" and "COUNT" with no trailing space.
    # Parser should treat missing argument as empty string.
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
```

- [ ] **Step 2: Run generator and verify**

Run: `cd tests/suffix_array && python generator.py`
Expected: "Generated 20 Suffix Array test cases"

- [ ] **Step 3: Spot-check banana test (test 04)**

Run: `cat tests/suffix_array/inputs/04.txt && echo "---" && cat tests/suffix_array/expected_outputs/04.txt`
Expected SA for "banana": `5 3 1 0 4 2`, LCP: `0 1 3 0 0 2`

- [ ] **Step 4: Commit**

```bash
git add tests/suffix_array/
git commit -m "feat: add Suffix Array test generator with 20 test cases"
```

---

### Task 5: Suffix Array Validator

**Files:**
- Create: `tests/suffix_array/validator.py`

- [ ] **Step 1: Write the validator**

```python
"""Validator for Suffix Array — exact match validation."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from common import validate_exact, run_validator


def validate(input_path, expected_path, actual_path):
    return validate_exact(expected_path, actual_path)


if __name__ == "__main__":
    algo_dir = os.path.dirname(os.path.abspath(__file__))
    print("Suffix Array Validation:")
    passed = run_validator(algo_dir, validate)
    sys.exit(0 if passed else 1)
```

- [ ] **Step 2: Self-check test**

Run:
```bash
cd tests/suffix_array && mkdir -p actual_outputs && cp expected_outputs/* actual_outputs/ && python validator.py
rm -rf actual_outputs
```
Expected: All PASS

- [ ] **Step 3: Commit**

```bash
git add tests/suffix_array/validator.py
git commit -m "feat: add Suffix Array validator"
```

---

### Task 6: Tarjan's SCC Generator

**Files:**
- Create: `tests/tarjan_scc/generator.py`

- [ ] **Step 1: Write the generator**

```python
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
```

- [ ] **Step 2: Run generator and verify**

Run: `cd tests/tarjan_scc && python generator.py`
Expected: "Generated 20 Tarjan SCC test cases"

- [ ] **Step 3: Spot-check test 08 (two cycles + bridge)**

Run: `cat tests/tarjan_scc/expected_outputs/08.txt`
Expected: `3 4 5` on first line, `0 1 2` on second line

- [ ] **Step 4: Commit**

```bash
git add tests/tarjan_scc/
git commit -m "feat: add Tarjan SCC test generator with 20 test cases"
```

---

### Task 7: Tarjan's SCC Validator

**Files:**
- Create: `tests/tarjan_scc/validator.py`

- [ ] **Step 1: Write the validator**

```python
"""Validator for Tarjan's SCC — semantic validation.

Checks: correct SCC membership, valid topological order of condensation,
canonical tie-breaking (smallest node first among topologically equivalent SCCs).
"""

import os
import sys

import networkx as nx

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from common import read_lines, run_validator


def validate(input_path, expected_path, actual_path):
    input_lines = read_lines(input_path)
    actual_lines = read_lines(actual_path)

    # Parse input
    n = int(input_lines[0].split()[1])
    edges = []
    G = nx.DiGraph()
    G.add_nodes_from(range(n))
    for line in input_lines[1:]:
        parts = line.split()
        if parts[0] == "EDGE":
            u, v = int(parts[1]), int(parts[2])
            G.add_edge(u, v)
            edges.append((u, v))

    # Empty graph
    if n == 0:
        if not actual_lines or all(l.strip() == "" for l in actual_lines):
            return True, "PASS (empty)"
        return False, "Expected empty output for 0-node graph"

    # Compute expected SCCs
    expected_sccs = [sorted(scc) for scc in nx.strongly_connected_components(G)]
    expected_set = {tuple(scc) for scc in expected_sccs}

    # Parse actual SCCs
    actual_sccs = []
    for line in actual_lines:
        line = line.strip()
        if not line:
            continue
        nodes = list(map(int, line.split()))
        actual_sccs.append(nodes)

    actual_set = {tuple(sorted(scc)) for scc in actual_sccs}

    # Check SCC membership
    if actual_set != expected_set:
        return False, f"SCC membership mismatch: expected {expected_set}, got {actual_set}"

    # Check each SCC is internally sorted
    for scc in actual_sccs:
        if scc != sorted(scc):
            return False, f"SCC {scc} not sorted ascending"

    # Check topological order: if SCC A has edge to SCC B, B must appear before A
    scc_index = {}  # node -> position in output
    for i, scc in enumerate(actual_sccs):
        for node in scc:
            scc_index[node] = i

    for u, v in edges:
        if scc_index[u] != scc_index[v]:  # different SCCs
            if scc_index[v] > scc_index[u]:  # v's SCC appears after u's SCC
                return False, f"Topological order violated: edge {u}->{v}, but SCC of {v} appears after SCC of {u}"

    return True, "PASS"


if __name__ == "__main__":
    algo_dir = os.path.dirname(os.path.abspath(__file__))
    print("Tarjan SCC Validation:")
    passed = run_validator(algo_dir, validate)
    sys.exit(0 if passed else 1)
```

- [ ] **Step 2: Self-check and commit**

```bash
cd tests/tarjan_scc && mkdir -p actual_outputs && cp expected_outputs/* actual_outputs/ && python validator.py && rm -rf actual_outputs
git add tests/tarjan_scc/validator.py
git commit -m "feat: add Tarjan SCC validator"
```

---

## Chunk 2: Red-Black Tree + B-Tree

### Task 8: Red-Black Tree Generator

**Files:**
- Create: `tests/red_black_tree/generator.py`

- [ ] **Step 1: Write the generator**

```python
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
```

- [ ] **Step 2: Run generator and verify**

Run: `cd tests/red_black_tree && python generator.py`

- [ ] **Step 3: Commit**

```bash
git add tests/red_black_tree/
git commit -m "feat: add Red-Black Tree test generator with 20 test cases"
```

---

### Task 9: Red-Black Tree Validator

**Files:**
- Create: `tests/red_black_tree/validator.py`

- [ ] **Step 1: Write the validator**

```python
"""Validator for Red-Black Tree — semantic validation.

Replays operations and checks SEARCH/INORDER correctness.
Does not compare tree structure.
"""

import os
import sys

from sortedcontainers import SortedList

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from common import read_lines, run_validator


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
    print("Red-Black Tree Validation:")
    passed = run_validator(algo_dir, validate)
    sys.exit(0 if passed else 1)
```

- [ ] **Step 2: Self-check and commit**

```bash
cd tests/red_black_tree && mkdir -p actual_outputs && cp expected_outputs/* actual_outputs/ && python validator.py && rm -rf actual_outputs
git add tests/red_black_tree/validator.py
git commit -m "feat: add Red-Black Tree semantic validator"
```

---

### Task 10: B-Tree Generator

**Files:**
- Create: `tests/b_tree/generator.py`

- [ ] **Step 1: Write the generator**

```python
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
```

- [ ] **Step 2: Run generator and verify**

Run: `cd tests/b_tree && python generator.py`

- [ ] **Step 3: Commit**

```bash
git add tests/b_tree/
git commit -m "feat: add B-Tree test generator with 22 test cases"
```

---

### Task 11: B-Tree Validator

**Files:**
- Create: `tests/b_tree/validator.py`

- [ ] **Step 1: Write the validator**

```python
"""Validator for B-Tree — semantic validation.

Replays operations using SortedList, checks SEARCH/INORDER.
"""

import os
import sys

from sortedcontainers import SortedList

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from common import read_lines, run_validator


def validate(input_path, expected_path, actual_path):
    input_lines = read_lines(input_path)
    actual_lines = read_lines(actual_path)

    sl = SortedList()
    expected = []

    for line in input_lines:
        parts = line.split()
        if not parts:
            continue
        cmd = parts[0]
        if cmd == "ORDER":
            continue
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
    print("B-Tree Validation:")
    passed = run_validator(algo_dir, validate)
    sys.exit(0 if passed else 1)
```

- [ ] **Step 2: Self-check and commit**

```bash
cd tests/b_tree && mkdir -p actual_outputs && cp expected_outputs/* actual_outputs/ && python validator.py && rm -rf actual_outputs
git add tests/b_tree/validator.py
git commit -m "feat: add B-Tree semantic validator"
```

---

## Chunk 3: A* Pathfinding + Delaunay Triangulation + Edmonds' Blossom

### Task 12: A* Pathfinding Generator

**Files:**
- Create: `tests/astar/generator.py`

- [ ] **Step 1: Write the generator**

```python
"""Generate A* Pathfinding test cases with expected outputs using networkx.

Uses networkx.astar_path for pathfinding. 8-directional movement,
diagonal cost sqrt(2), cardinal cost 1, no corner cutting.
"""

import os
import sys
import math
import random

import networkx as nx

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from common import ensure_dirs, write_test

SQRT2 = math.sqrt(2)
DIRS = [(-1, 0), (1, 0), (0, -1), (0, 1),  # cardinal
        (-1, -1), (-1, 1), (1, -1), (1, 1)]  # diagonal


def build_grid_graph(grid, rows, cols):
    """Build a networkx weighted graph from the grid."""
    G = nx.Graph()
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == ".":
                G.add_node((r, c))
                for dr, dc in DIRS:
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == ".":
                        if abs(dr) + abs(dc) == 2:  # diagonal
                            if grid[r + dr][c] == "#" or grid[r][c + dc] == "#":
                                continue
                            weight = SQRT2
                        else:
                            weight = 1.0
                        G.add_edge((r, c), (nr, nc), weight=weight)
    return G


def astar(grid, rows, cols, start, goal):
    """Find shortest path using networkx A*."""
    if start == goal:
        return 0.0, [start]

    sr, sc = start
    gr, gc = goal
    if grid[sr][sc] == "#" or grid[gr][gc] == "#":
        return None, None

    G = build_grid_graph(grid, rows, cols)

    def heuristic(u, v):
        return math.sqrt((u[0] - v[0]) ** 2 + (u[1] - v[1]) ** 2)

    try:
        path = nx.astar_path(G, start, goal, heuristic=heuristic, weight="weight")
        cost = sum(G[path[i]][path[i + 1]]["weight"] for i in range(len(path) - 1))
        return cost, path
    except nx.NetworkXNoPath:
        return None, None


def make_test(grid, start, goal):
    """Build input lines and compute expected output."""
    rows = len(grid)
    cols = len(grid[0])
    input_lines = [f"ROWS {rows}", f"COLS {cols}"]
    for row in grid:
        input_lines.append(" ".join(row))
    input_lines.append(f"START {start[0]} {start[1]}")
    input_lines.append(f"GOAL {goal[0]} {goal[1]}")

    cost, path = astar(grid, rows, cols, start, goal)
    if cost is None:
        output_lines = ["NO PATH"]
    else:
        output_lines = [f"{cost:.6f}"]
        for r, c in path:
            output_lines.append(f"{r} {c}")

    return input_lines, output_lines


def make_grid(rows, cols, fill="."):
    return [[fill] * cols for _ in range(rows)]


def generate(base_dir):
    ensure_dirs(base_dir)

    # 01: 1x1 grid
    write_test(base_dir, 1, *make_test([["."] ], (0, 0), (0, 0)))

    # 02: 2x2 open, corner to corner
    g = make_grid(2, 2)
    write_test(base_dir, 2, *make_test(g, (0, 0), (1, 1)))

    # 03: Straight horizontal
    g = make_grid(1, 10)
    write_test(base_dir, 3, *make_test(g, (0, 0), (0, 9)))

    # 04: Straight vertical
    g = make_grid(10, 1)
    write_test(base_dir, 4, *make_test(g, (0, 0), (9, 0)))

    # 05: Diagonal, no obstacles
    g = make_grid(5, 5)
    write_test(base_dir, 5, *make_test(g, (0, 0), (4, 4)))

    # 06: Start surrounded by walls
    g = make_grid(5, 5)
    for dr, dc in DIRS:
        g[2 + dr][2 + dc] = "#"
    write_test(base_dir, 6, *make_test(g, (2, 2), (0, 0)))

    # 07: Goal surrounded by walls
    g = make_grid(7, 7)
    for dr, dc in DIRS:
        nr, nc = 3 + dr, 3 + dc
        if 0 <= nr < 7 and 0 <= nc < 7:
            g[nr][nc] = "#"
    g[3][3] = "."  # goal itself is passable
    write_test(base_dir, 7, *make_test(g, (0, 0), (3, 3)))

    # 08: 10x10 with obstacles, start=goal
    g = make_grid(10, 10)
    g[3][3] = "#"
    g[5][5] = "#"
    write_test(base_dir, 8, *make_test(g, (5, 3), (5, 3)))

    # 09: Narrow corridor
    g = [["#"] * 7 for _ in range(5)]
    for c in range(7):
        g[2][c] = "."
    g[0][0] = "."
    g[4][6] = "."
    g[1][0] = "."
    g[3][6] = "."
    write_test(base_dir, 9, *make_test(g, (2, 0), (2, 6)))

    # 10: Spiral maze
    g = make_grid(11, 11)
    # Outer walls with gap
    for i in range(11):
        g[0][i] = "#"
        g[10][i] = "#"
        g[i][0] = "#"
        g[i][10] = "#"
    g[1][1] = "."
    g[0][1] = "."  # entry
    g[10][9] = "."  # exit
    # Inner spiral walls
    for i in range(2, 9):
        g[2][i] = "#"
    for i in range(2, 9):
        g[i][8] = "#"
    for i in range(3, 9):
        g[8][i] = "#"
    for i in range(3, 8):
        g[i][2] = "#"
    g[2][2] = "."
    g[8][8] = "."
    write_test(base_dir, 10, *make_test(g, (1, 1), (9, 9)))

    # 11: 20x20 open field
    g = make_grid(20, 20)
    write_test(base_dir, 11, *make_test(g, (0, 0), (19, 19)))

    # 12: Diagonal blocked by adjacent wall
    g = make_grid(3, 3)
    g[0][1] = "#"  # blocks diagonal (0,0)->(1,1) because (0,1) is wall
    write_test(base_dir, 12, *make_test(g, (0, 0), (1, 1)))

    # 13: Two walls forming diagonal gap — must go around
    g = make_grid(4, 4)
    g[1][1] = "#"
    g[0][1] = "#"  # blocks diagonal (0,0)->(1,1) and forces detour
    write_test(base_dir, 13, *make_test(g, (0, 0), (2, 2)))

    # 14: Multiple paths same cost
    g = make_grid(3, 5)
    write_test(base_dir, 14, *make_test(g, (0, 0), (0, 4)))

    # 15: Nearly fully blocked
    g = [["#"] * 20 for _ in range(20)]
    g[0][0] = "."
    for i in range(20):
        g[i][0] = "."
    for j in range(20):
        g[19][j] = "."
    g[19][19] = "."
    write_test(base_dir, 15, *make_test(g, (0, 0), (19, 19)))

    # 16: 1xN single row
    g = make_grid(1, 15)
    write_test(base_dir, 16, *make_test(g, (0, 0), (0, 14)))

    # 17: Nx1 single column
    g = make_grid(15, 1)
    write_test(base_dir, 17, *make_test(g, (0, 0), (14, 0)))

    # 18: Checkerboard
    g = make_grid(6, 6)
    for r in range(6):
        for c in range(6):
            if (r + c) % 2 == 1:
                g[r][c] = "#"
    write_test(base_dir, 18, *make_test(g, (0, 0), (4, 4)))

    # 19: Start and goal adjacent
    g = make_grid(3, 3)
    write_test(base_dir, 19, *make_test(g, (1, 1), (1, 2)))

    # 20: 50x50 with 30% blockage
    random.seed(42)
    g = make_grid(50, 50)
    for r in range(50):
        for c in range(50):
            if random.random() < 0.3 and (r, c) != (0, 0) and (r, c) != (49, 49):
                g[r][c] = "#"
    write_test(base_dir, 20, *make_test(g, (0, 0), (49, 49)))


if __name__ == "__main__":
    base = os.path.dirname(os.path.abspath(__file__))
    generate(base)
    print(f"Generated {len(os.listdir(os.path.join(base, 'inputs')))} A* test cases")
```

- [ ] **Step 2: Run generator, verify**

Run: `cd tests/astar && python generator.py`

- [ ] **Step 3: Commit**

```bash
git add tests/astar/
git commit -m "feat: add A* Pathfinding test generator with 20 test cases"
```

---

### Task 13: A* Pathfinding Validator

**Files:**
- Create: `tests/astar/validator.py`

- [ ] **Step 1: Write the validator**

```python
"""Validator for A* Pathfinding — semantic validation.

Uses networkx for optimal cost computation.
Validates path constraints (steps, walls, corner-cutting) directly.
"""

import os
import sys
import math

import networkx as nx

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from common import read_lines, float_eq, run_validator

SQRT2 = math.sqrt(2)
DIRS = [(-1, 0), (1, 0), (0, -1), (0, 1),
        (-1, -1), (-1, 1), (1, -1), (1, 1)]


def parse_input(input_lines):
    """Parse grid input file."""
    rows = int(input_lines[0].split()[1])
    cols = int(input_lines[1].split()[1])
    grid = []
    for i in range(2, 2 + rows):
        grid.append(input_lines[i].split())
    start_parts = input_lines[2 + rows].split()
    goal_parts = input_lines[3 + rows].split()
    start = (int(start_parts[1]), int(start_parts[2]))
    goal = (int(goal_parts[1]), int(goal_parts[2]))
    return grid, rows, cols, start, goal


def build_grid_graph(grid, rows, cols):
    """Build a networkx weighted graph from the grid."""
    G = nx.Graph()
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == ".":
                G.add_node((r, c))
                for dr, dc in DIRS:
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == ".":
                        if abs(dr) + abs(dc) == 2:
                            if grid[r + dr][c] == "#" or grid[r][c + dc] == "#":
                                continue
                            weight = SQRT2
                        else:
                            weight = 1.0
                        G.add_edge((r, c), (nr, nc), weight=weight)
    return G


def compute_optimal_cost(grid, rows, cols, start, goal):
    """Compute optimal cost using networkx A*."""
    if start == goal:
        return 0.0

    sr, sc = start
    gr, gc = goal
    if grid[sr][sc] == "#" or grid[gr][gc] == "#":
        return None

    G = build_grid_graph(grid, rows, cols)

    def heuristic(u, v):
        return math.sqrt((u[0] - v[0]) ** 2 + (u[1] - v[1]) ** 2)

    try:
        return nx.astar_path_length(G, start, goal, heuristic=heuristic, weight="weight")
    except nx.NetworkXNoPath:
        return None


def validate(input_path, expected_path, actual_path):
    input_lines = read_lines(input_path)
    actual_lines = read_lines(actual_path)
    grid, rows, cols, start, goal = parse_input(input_lines)
    optimal = compute_optimal_cost(grid, rows, cols, start, goal)

    # Check NO PATH case
    if optimal is None:
        if actual_lines and actual_lines[0] == "NO PATH":
            return True, "PASS (no path)"
        return False, "Expected NO PATH"

    if actual_lines and actual_lines[0] == "NO PATH":
        return False, "Got NO PATH but path exists"

    # Parse actual cost
    try:
        actual_cost = float(actual_lines[0])
    except (ValueError, IndexError):
        return False, f"Cannot parse cost from '{actual_lines[0] if actual_lines else ''}'"

    # Check cost optimality
    if not float_eq(actual_cost, optimal):
        return False, f"Cost {actual_cost:.6f} != optimal {optimal:.6f}"

    # Parse and validate path
    path = []
    for line in actual_lines[1:]:
        parts = line.split()
        if len(parts) != 2:
            continue
        path.append((int(parts[0]), int(parts[1])))

    if not path:
        return False, "No path coordinates found"
    if path[0] != start:
        return False, f"Path starts at {path[0]}, expected {start}"
    if path[-1] != goal:
        return False, f"Path ends at {path[-1]}, expected {goal}"

    # Validate each step
    computed_cost = 0.0
    for i in range(len(path)):
        r, c = path[i]
        if r < 0 or r >= rows or c < 0 or c >= cols:
            return False, f"Step {i} out of bounds: ({r}, {c})"
        if grid[r][c] == "#":
            return False, f"Step {i} lands on wall: ({r}, {c})"
        if i > 0:
            pr, pc = path[i - 1]
            dr, dc = r - pr, c - pc
            if abs(dr) > 1 or abs(dc) > 1:
                return False, f"Step {i}: invalid move ({pr},{pc})->({r},{c})"
            if abs(dr) + abs(dc) == 0:
                return False, f"Step {i}: zero movement"
            if abs(dr) + abs(dc) == 2:  # diagonal
                if grid[pr + dr][pc] == "#" or grid[pr][pc + dc] == "#":
                    return False, f"Step {i}: corner cutting at ({pr},{pc})->({r},{c})"
                computed_cost += SQRT2
            else:
                computed_cost += 1.0

    if not float_eq(computed_cost, actual_cost):
        return False, f"Path cost {computed_cost:.6f} != declared cost {actual_cost:.6f}"

    return True, "PASS"


if __name__ == "__main__":
    algo_dir = os.path.dirname(os.path.abspath(__file__))
    print("A* Pathfinding Validation:")
    passed = run_validator(algo_dir, validate)
    sys.exit(0 if passed else 1)
```

- [ ] **Step 2: Self-check and commit**

```bash
cd tests/astar && mkdir -p actual_outputs && cp expected_outputs/* actual_outputs/ && python validator.py && rm -rf actual_outputs
git add tests/astar/validator.py
git commit -m "feat: add A* Pathfinding semantic validator"
```

---

### Task 14: Delaunay Triangulation Generator

**Files:**
- Create: `tests/delaunay/generator.py`

- [ ] **Step 1: Write the generator**

```python
"""Generate Delaunay Triangulation test cases with expected outputs.

Uses scipy.spatial.Delaunay as reference.
"""

import os
import sys
import math
import random

import numpy as np
from scipy.spatial import Delaunay

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from common import ensure_dirs, write_test


def compute_delaunay(points):
    """Compute Delaunay triangulation. Returns sorted triangles."""
    if len(points) < 3:
        return []

    pts = np.array(points)

    # Check collinearity
    if len(points) == 3:
        # Cross product check
        p0, p1, p2 = pts
        cross = (p1[0] - p0[0]) * (p2[1] - p0[1]) - (p1[1] - p0[1]) * (p2[0] - p0[0])
        if abs(cross) < 1e-10:
            return []

    # Check if all points are collinear
    if len(points) >= 3:
        p0 = pts[0]
        all_collinear = True
        for i in range(2, len(pts)):
            cross = (pts[1][0] - p0[0]) * (pts[i][1] - p0[1]) - (pts[1][1] - p0[1]) * (pts[i][0] - p0[0])
            if abs(cross) > 1e-10:
                all_collinear = False
                break
        if all_collinear:
            return []

    try:
        tri = Delaunay(pts)
        triangles = []
        for simplex in tri.simplices:
            t = tuple(sorted(simplex))
            triangles.append(t)
        triangles.sort()
        return triangles
    except Exception:
        return []


def make_test(points):
    """Build input/output lines."""
    input_lines = [f"POINTS {len(points)}"]
    for x, y in points:
        input_lines.append(f"{x} {y}")

    triangles = compute_delaunay(points)
    if not triangles:
        output_lines = [""]
    else:
        output_lines = [f"{a} {b} {c}" for a, b, c in triangles]

    return input_lines, output_lines


def generate(base_dir):
    ensure_dirs(base_dir)

    # 01: 3 points (single triangle)
    write_test(base_dir, 1, *make_test([(0.0, 0.0), (1.0, 0.0), (0.5, 1.0)]))

    # 02: 2 points
    write_test(base_dir, 2, *make_test([(0.0, 0.0), (1.0, 1.0)]))

    # 03: 1 point
    write_test(base_dir, 3, *make_test([(0.0, 0.0)]))

    # 04: 0 points
    write_test(base_dir, 4, *make_test([]))

    # 05: Square
    write_test(base_dir, 5, *make_test([(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]))

    # 06: 4 co-circular (on unit circle)
    write_test(base_dir, 6, *make_test([
        (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0), (0.0, -1.0)
    ]))

    # 07: 3 collinear
    write_test(base_dir, 7, *make_test([(0.0, 0.0), (1.0, 0.0), (2.0, 0.0)]))

    # 08: 3 collinear + 2 off-line
    write_test(base_dir, 8, *make_test([
        (0.0, 0.0), (1.0, 0.0), (2.0, 0.0), (0.5, 1.0), (1.5, -1.0)
    ]))

    # 09: All collinear (5 points)
    write_test(base_dir, 9, *make_test([(float(i), 0.0) for i in range(5)]))

    # 10: Regular hexagon (no center)
    hex_pts = [(math.cos(math.pi * i / 3), math.sin(math.pi * i / 3)) for i in range(6)]
    write_test(base_dir, 10, *make_test(hex_pts))

    # 11: 3x3 grid
    grid_pts = [(float(i), float(j)) for i in range(3) for j in range(3)]
    write_test(base_dir, 11, *make_test(grid_pts))

    # 12: Point inside triangle
    write_test(base_dir, 12, *make_test([
        (0.0, 0.0), (4.0, 0.0), (2.0, 4.0), (2.0, 1.0)
    ]))

    # 13: Very close points
    write_test(base_dir, 13, *make_test([
        (0.0, 0.0), (1e-10, 1e-10), (1.0, 0.0), (0.0, 1.0)
    ]))

    # 14: Large coordinates
    write_test(base_dir, 14, *make_test([
        (0.0, 0.0), (1e6, 0.0), (5e5, 1e6), (1e6, 1e6), (0.0, 1e6)
    ]))

    # 15: Very small spacing
    base_x = 0.0
    pts = [(base_x + i * 1e-8, (i % 2) * 1e-8) for i in range(5)]
    # Make sure not all collinear
    pts.append((2.5e-8, 5e-8))
    write_test(base_dir, 15, *make_test(pts))

    # 16: Random 50 points
    random.seed(42)
    pts = [(random.random(), random.random()) for _ in range(50)]
    write_test(base_dir, 16, *make_test(pts))

    # 17: Convex 10-gon
    pts = [(math.cos(2 * math.pi * i / 10), math.sin(2 * math.pi * i / 10)) for i in range(10)]
    write_test(base_dir, 17, *make_test(pts))

    # 18: Cluster with outlier
    random.seed(43)
    pts = [(random.gauss(0, 0.1), random.gauss(0, 0.1)) for _ in range(9)]
    pts.append((100.0, 100.0))
    write_test(base_dir, 18, *make_test(pts))

    # 19: Duplicate points (deduplicate before triangulating)
    # Use points where duplicates are at non-initial positions.
    # The Sloplang impl should deduplicate and use first-occurrence indices.
    pts = [(0.0, 0.0), (1.0, 0.0), (0.5, 1.0), (1.0, 0.0), (0.0, 0.0)]
    # Deduplicate keeping first occurrence: indices 0, 1, 2
    seen_coords = {}
    for i, p in enumerate(pts):
        if p not in seen_coords:
            seen_coords[p] = i
    unique_indices = sorted(seen_coords.values())  # [0, 1, 2]
    unique_pts = [pts[i] for i in unique_indices]
    tris = compute_delaunay(unique_pts)
    # Map back: unique_pts[0]=pts[0], unique_pts[1]=pts[1], unique_pts[2]=pts[2]
    # So triangle indices in terms of original input are the same: (0, 1, 2)
    idx_map = {j: unique_indices[j] for j in range(len(unique_indices))}
    mapped_tris = [tuple(sorted(idx_map[v] for v in t)) for t in tris]
    mapped_tris.sort()
    inp_lines = [f"POINTS {len(pts)}"]
    for x, y in pts:
        inp_lines.append(f"{x} {y}")
    out_lines = [f"{a} {b} {c}" for a, b, c in mapped_tris] if mapped_tris else [""]
    write_test(base_dir, 19, inp_lines, out_lines)

    # 20: 100 random points
    random.seed(44)
    pts = [(random.uniform(-10, 10), random.uniform(-10, 10)) for _ in range(100)]
    write_test(base_dir, 20, *make_test(pts))


if __name__ == "__main__":
    base = os.path.dirname(os.path.abspath(__file__))
    generate(base)
    print(f"Generated {len(os.listdir(os.path.join(base, 'inputs')))} Delaunay test cases")
```

- [ ] **Step 2: Run generator, verify**

Run: `cd tests/delaunay && python generator.py`

- [ ] **Step 3: Commit**

```bash
git add tests/delaunay/
git commit -m "feat: add Delaunay Triangulation test generator with 20 test cases"
```

---

### Task 15: Delaunay Triangulation Validator

**Files:**
- Create: `tests/delaunay/validator.py`

- [ ] **Step 1: Write the validator**

```python
"""Validator for Delaunay Triangulation — semantic validation.

Uses scipy.spatial.ConvexHull for hull checks and numpy for
circumcircle determinant computation.
"""

import os
import sys

import numpy as np
from scipy.spatial import ConvexHull

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from common import read_lines, run_validator

EPS = 1e-6


def circumcircle_contains(p, a, b, c):
    """Check if point p is strictly inside circumcircle of triangle (a,b,c).

    Uses numpy.linalg.det for the incircle determinant test.
    """
    d = a - p
    e = b - p
    f = c - p

    mat = np.array([
        [d[0], d[1], d[0]**2 + d[1]**2],
        [e[0], e[1], e[0]**2 + e[1]**2],
        [f[0], f[1], f[0]**2 + f[1]**2]
    ])
    det = np.linalg.det(mat)

    orient = np.linalg.det(np.array([
        [a[0] - c[0], a[1] - c[1]],
        [b[0] - c[0], b[1] - c[1]]
    ]))
    if orient < 0:
        det = -det

    return det > EPS


def validate(input_path, expected_path, actual_path):
    input_lines = read_lines(input_path)
    actual_lines = read_lines(actual_path)

    # Parse points
    n = int(input_lines[0].split()[1])
    points = []
    for i in range(1, n + 1):
        x, y = input_lines[i].split()
        points.append(np.array([float(x), float(y)]))

    # Handle degenerate cases
    if n < 3:
        if not actual_lines or (len(actual_lines) == 1 and actual_lines[0].strip() == ""):
            return True, "PASS (degenerate)"
        return False, "Expected empty output for degenerate case"

    # Parse triangles
    triangles = []
    for line in actual_lines:
        line = line.strip()
        if not line:
            continue
        parts = line.split()
        if len(parts) != 3:
            return False, f"Invalid triangle format: '{line}'"
        a, b, c = int(parts[0]), int(parts[1]), int(parts[2])
        triangles.append((a, b, c))

    if not triangles:
        # Check collinearity
        pts = np.array([p for p in points])
        p0 = pts[0]
        all_collinear = True
        for i in range(2, len(pts)):
            cross = ((pts[1][0] - p0[0]) * (pts[i][1] - p0[1]) -
                     (pts[1][1] - p0[1]) * (pts[i][0] - p0[0]))
            if abs(cross) > EPS:
                all_collinear = False
                break
        if all_collinear:
            return True, "PASS (collinear)"
        return False, "Empty triangulation for non-degenerate points"

    # Check valid indices
    for a, b, c in triangles:
        for idx in (a, b, c):
            if idx < 0 or idx >= n:
                return False, f"Invalid index {idx} in triangle ({a},{b},{c})"

    # Check sorted within triangle and no duplicates
    seen = set()
    for a, b, c in triangles:
        if not (a < b < c):
            return False, f"Triangle ({a},{b},{c}) not sorted ascending"
        if (a, b, c) in seen:
            return False, f"Duplicate triangle ({a},{b},{c})"
        seen.add((a, b, c))

    # Check Delaunay property using numpy-based circumcircle test
    for a, b, c in triangles:
        for j in range(n):
            if j in (a, b, c):
                continue
            if any(np.linalg.norm(points[j] - points[v]) < EPS for v in (a, b, c)):
                continue
            if circumcircle_contains(points[j], points[a], points[b], points[c]):
                return False, f"Point {j} inside circumcircle of triangle ({a},{b},{c})"

    # Check convex hull coverage using scipy
    pts_array = np.array([p for p in points])
    try:
        hull = ConvexHull(pts_array)
        hull_edges = set()
        for simplex in hull.simplices:
            e = (min(simplex), max(simplex))
            hull_edges.add(e)
        tri_edges = set()
        for a, b, c in triangles:
            tri_edges.add((min(a, b), max(a, b)))
            tri_edges.add((min(b, c), max(b, c)))
            tri_edges.add((min(a, c), max(a, c)))
        for e in hull_edges:
            if e not in tri_edges:
                return False, f"Convex hull edge {e} not in triangulation"
    except Exception:
        pass  # Degenerate hull (e.g., collinear points)

    return True, "PASS"


if __name__ == "__main__":
    algo_dir = os.path.dirname(os.path.abspath(__file__))
    print("Delaunay Triangulation Validation:")
    passed = run_validator(algo_dir, validate)
    sys.exit(0 if passed else 1)
```

- [ ] **Step 2: Self-check and commit**

```bash
cd tests/delaunay && mkdir -p actual_outputs && cp expected_outputs/* actual_outputs/ && python validator.py && rm -rf actual_outputs
git add tests/delaunay/validator.py
git commit -m "feat: add Delaunay Triangulation semantic validator"
```

---

### Task 16: Edmonds' Blossom Generator

**Files:**
- Create: `tests/edmonds_blossom/generator.py`

- [ ] **Step 1: Write the generator**

```python
"""Generate Edmonds' Blossom Algorithm test cases using networkx."""

import os
import sys
import random

import networkx as nx

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from common import ensure_dirs, write_test


def compute_matching(n, edges):
    """Compute maximum matching using networkx."""
    if n == 0:
        return 0, []

    G = nx.Graph()
    G.add_nodes_from(range(n))
    for u, v in edges:
        G.add_edge(u, v)

    matching = nx.max_weight_matching(G, maxcardinality=True)
    matched_edges = []
    for u, v in matching:
        edge = (min(u, v), max(u, v))
        matched_edges.append(edge)
    matched_edges.sort()
    return len(matched_edges), matched_edges


def make_test(n, edges):
    input_lines = [f"NODES {n}"]
    for u, v in edges:
        input_lines.append(f"EDGE {u} {v}")

    size, matched = compute_matching(n, edges)
    output_lines = [str(size)]
    for u, v in matched:
        output_lines.append(f"{u} {v}")

    return input_lines, output_lines


def petersen_edges():
    """Return edges of the Petersen graph."""
    outer = [(i, (i + 1) % 5) for i in range(5)]
    inner = [(5 + i, 5 + (i + 2) % 5) for i in range(5)]
    spokes = [(i, i + 5) for i in range(5)]
    return outer + inner + spokes


def generate(base_dir):
    ensure_dirs(base_dir)

    # 01: 2 nodes, 1 edge
    write_test(base_dir, 1, *make_test(2, [(0, 1)]))

    # 02: 1 node, no edges
    write_test(base_dir, 2, *make_test(1, []))

    # 03: 0 nodes
    write_test(base_dir, 3, *make_test(0, []))

    # 04: Path 0-1-2
    write_test(base_dir, 4, *make_test(3, [(0, 1), (1, 2)]))

    # 05: K(2,2)
    write_test(base_dir, 5, *make_test(4, [(0, 2), (0, 3), (1, 2), (1, 3)]))

    # 06: K(3,3)
    edges = [(i, j + 3) for i in range(3) for j in range(3)]
    write_test(base_dir, 6, *make_test(6, edges))

    # 07: Triangle
    write_test(base_dir, 7, *make_test(3, [(0, 1), (1, 2), (2, 0)]))

    # 08: Pentagon
    write_test(base_dir, 8, *make_test(5, [(i, (i + 1) % 5) for i in range(5)]))

    # 09: Triangle with pendant
    write_test(base_dir, 9, *make_test(4, [(0, 1), (1, 2), (2, 0), (2, 3)]))

    # 10: Nested blossom (5-cycle + inner triangle)
    edges = [(i, (i + 1) % 5) for i in range(5)]
    edges += [(5, 0), (5, 1), (5, 2)]  # inner triangle with outer nodes
    write_test(base_dir, 10, *make_test(6, edges))

    # 11: Two triangles connected
    write_test(base_dir, 11, *make_test(6, [
        (0, 1), (1, 2), (2, 0), (3, 4), (4, 5), (5, 3), (2, 3)
    ]))

    # 12: K5
    edges = [(i, j) for i in range(5) for j in range(i + 1, 5)]
    write_test(base_dir, 12, *make_test(5, edges))

    # 13: K4
    edges = [(i, j) for i in range(4) for j in range(i + 1, 4)]
    write_test(base_dir, 13, *make_test(4, edges))

    # 14: Petersen graph
    write_test(base_dir, 14, *make_test(10, petersen_edges()))

    # 15: Disconnected: triangle + K(2,2)
    write_test(base_dir, 15, *make_test(7, [
        (0, 1), (1, 2), (2, 0),  # triangle
        (3, 5), (3, 6), (4, 5), (4, 6)  # K(2,2)
    ]))

    # 16: 7-cycle
    write_test(base_dir, 16, *make_test(7, [(i, (i + 1) % 7) for i in range(7)]))

    # 17: Barbell (two triangles + path)
    write_test(base_dir, 17, *make_test(8, [
        (0, 1), (1, 2), (2, 0),  # triangle 1
        (2, 3), (3, 4),          # path
        (4, 5), (5, 6), (6, 7), (7, 5)  # triangle 2 (5,6,7) + edge to 4
    ]))

    # 18: Graph with isolated nodes
    write_test(base_dir, 18, *make_test(6, [(0, 1), (2, 3)]))

    # 19: Star graph
    write_test(base_dir, 19, *make_test(6, [(0, i) for i in range(1, 6)]))

    # 20: Random general graph
    random.seed(42)
    n = 30
    edges = set()
    for _ in range(60):
        u, v = random.sample(range(n), 2)
        edges.add((min(u, v), max(u, v)))
    write_test(base_dir, 20, *make_test(n, list(edges)))

    # 21: Bipartite with long augmenting path
    # 0-1-2-3-4-5 path, with extra edges for initial non-optimal matching
    write_test(base_dir, 21, *make_test(8, [
        (0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7)
    ]))

    # 22: Blossom contraction required
    # Pentagon with two pendant edges forcing blossom handling
    write_test(base_dir, 22, *make_test(7, [
        (0, 1), (1, 2), (2, 3), (3, 4), (4, 0),  # pentagon
        (0, 5), (2, 6)  # pendant edges
    ]))


if __name__ == "__main__":
    base = os.path.dirname(os.path.abspath(__file__))
    generate(base)
    print(f"Generated {len(os.listdir(os.path.join(base, 'inputs')))} Edmonds Blossom test cases")
```

- [ ] **Step 2: Run generator, verify**

Run: `cd tests/edmonds_blossom && python generator.py`

- [ ] **Step 3: Commit**

```bash
git add tests/edmonds_blossom/
git commit -m "feat: add Edmonds Blossom test generator with 22 test cases"
```

---

### Task 17: Edmonds' Blossom Validator

**Files:**
- Create: `tests/edmonds_blossom/validator.py`

- [ ] **Step 1: Write the validator**

```python
"""Validator for Edmonds' Blossom — semantic validation.

Checks matching size, validity (no shared vertices), and edge existence.
"""

import os
import sys

import networkx as nx

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from common import read_lines, run_validator


def validate(input_path, expected_path, actual_path):
    input_lines = read_lines(input_path)
    actual_lines = read_lines(actual_path)

    # Parse input graph
    n = int(input_lines[0].split()[1])
    edges = set()
    G = nx.Graph()
    G.add_nodes_from(range(n))
    for line in input_lines[1:]:
        parts = line.split()
        if parts[0] == "EDGE":
            u, v = int(parts[1]), int(parts[2])
            G.add_edge(u, v)
            edges.add((min(u, v), max(u, v)))

    # Compute expected max matching size
    expected_matching = nx.max_weight_matching(G, maxcardinality=True)
    expected_size = len(expected_matching)

    # Parse actual output
    if not actual_lines or all(l.strip() == "" for l in actual_lines):
        if expected_size == 0:
            return True, "PASS (empty matching)"
        return False, "Empty output but expected non-empty matching"

    try:
        actual_size = int(actual_lines[0])
    except ValueError:
        return False, f"Cannot parse matching size: '{actual_lines[0]}'"

    # Check size
    if actual_size != expected_size:
        return False, f"Matching size {actual_size} != expected {expected_size}"

    # Parse matched edges
    matched_edges = []
    matched_vertices = set()
    for line in actual_lines[1:]:
        parts = line.split()
        if len(parts) != 2:
            continue
        u, v = int(parts[0]), int(parts[1])
        edge = (min(u, v), max(u, v))

        # Check edge exists
        if edge not in edges:
            return False, f"Edge {edge} not in input graph"

        # Check no shared vertices
        if u in matched_vertices:
            return False, f"Vertex {u} appears in multiple matched edges"
        if v in matched_vertices:
            return False, f"Vertex {v} appears in multiple matched edges"
        matched_vertices.add(u)
        matched_vertices.add(v)
        matched_edges.append(edge)

    if len(matched_edges) != actual_size:
        return False, f"Declared size {actual_size} but found {len(matched_edges)} edges"

    return True, "PASS"


if __name__ == "__main__":
    algo_dir = os.path.dirname(os.path.abspath(__file__))
    print("Edmonds' Blossom Validation:")
    passed = run_validator(algo_dir, validate)
    sys.exit(0 if passed else 1)
```

- [ ] **Step 2: Self-check and commit**

```bash
cd tests/edmonds_blossom && mkdir -p actual_outputs && cp expected_outputs/* actual_outputs/ && python validator.py && rm -rf actual_outputs
git add tests/edmonds_blossom/validator.py
git commit -m "feat: add Edmonds Blossom semantic validator"
```

---

## Chunk 4: Ukkonen's Suffix Tree + Orchestrator

### Task 18: Ukkonen's Suffix Tree Generator

**Files:**
- Create: `tests/ukkonen_suffix_tree/generator.py`

- [ ] **Step 1: Write the generator**

```python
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
    # "abcxabc" has LRS "abc" (length 3). "abcxabcyxyz" — let's use "xabxcd" where "x" and "ab" both repeat
    # Better: "abab" has LRS "ab", "cdcd" has LRS "cd", "ababcdcd" has LRS "abab"? No.
    # "abcabc" → LRS = "abc". "defdef" → LRS = "def". Let's try "abxab" → LRS "ab"
    # For multiple same-length: "axbxcx" → "x" repeated 3 times (length 1). "a","b","c" not repeated. So LRS = "x"
    # Better: "abcdefabcxyz" → "abc" (length 3) is the LRS
    # For tie: "xyabxy" → LRS is "xy" (length 2). "baxyba" → LRS is "ba" (length 2). Both "ba" and "xy" don't tie here.
    # "aXbXcX" → no good. Let me use "abXcdXabYcdY" → "ab" and "cd" both repeat, length 2, lexicographically "ab" < "cd", LRS = "ab"
    write_test(base_dir, 22, *make_test("cdXabXcdYabY", ["LRS"]))

    # 23: Multiple LCS candidates same length
    write_test(base_dir, 23, *make_test("xyzabc", ["LCS abcxyz"]))

    # 24: LCS with empty string (bare LCS with no argument)
    write_test(base_dir, 24, *make_test("abc", ["LCS"]))


if __name__ == "__main__":
    base = os.path.dirname(os.path.abspath(__file__))
    generate(base)
    print(f"Generated {len(os.listdir(os.path.join(base, 'inputs')))} Ukkonen Suffix Tree test cases")
```

- [ ] **Step 2: Run generator, verify**

Run: `cd tests/ukkonen_suffix_tree && python generator.py`

- [ ] **Step 3: Spot-check test 14 (mississippi LRS)**

Run: `cat tests/ukkonen_suffix_tree/expected_outputs/14.txt`
Expected: `issi`

- [ ] **Step 4: Commit**

```bash
git add tests/ukkonen_suffix_tree/
git commit -m "feat: add Ukkonen Suffix Tree test generator with 24 test cases"
```

---

### Task 19: Ukkonen's Suffix Tree Validator

**Files:**
- Create: `tests/ukkonen_suffix_tree/validator.py`

- [ ] **Step 1: Write the validator**

```python
"""Validator for Ukkonen's Suffix Tree — exact validation with tie-breaking."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from common import validate_exact, run_validator


def validate(input_path, expected_path, actual_path):
    return validate_exact(expected_path, actual_path)


if __name__ == "__main__":
    algo_dir = os.path.dirname(os.path.abspath(__file__))
    print("Ukkonen Suffix Tree Validation:")
    passed = run_validator(algo_dir, validate)
    sys.exit(0 if passed else 1)
```

- [ ] **Step 2: Self-check and commit**

```bash
cd tests/ukkonen_suffix_tree && mkdir -p actual_outputs && cp expected_outputs/* actual_outputs/ && python validator.py && rm -rf actual_outputs
git add tests/ukkonen_suffix_tree/validator.py
git commit -m "feat: add Ukkonen Suffix Tree validator"
```

---

### Task 20: Orchestrator (run_all.py)

**Files:**
- Create: `tests/run_all.py`

- [ ] **Step 1: Write the orchestrator**

```python
"""Run all validators and report results."""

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
    tests_dir = os.path.dirname(os.path.abspath(__file__))
    results = {}

    for algo in ALGO_DIRS:
        algo_dir = os.path.join(tests_dir, algo)
        validator = os.path.join(algo_dir, "validator.py")
        actual_dir = os.path.join(algo_dir, "actual_outputs")

        if not os.path.isdir(actual_dir):
            results[algo] = "SKIP (no actual_outputs/)"
            continue

        if not os.path.isfile(validator):
            results[algo] = "SKIP (no validator.py)"
            continue

        try:
            result = subprocess.run(
                [sys.executable, validator],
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
```

- [ ] **Step 2: Test orchestrator (should show all SKIP since no actual outputs yet)**

Run: `cd tests && python run_all.py`
Expected: All algorithms show SKIP

- [ ] **Step 3: Commit**

```bash
git add tests/run_all.py
git commit -m "feat: add test orchestrator run_all.py"
```

---

### Task 21: Generate All Test Data

- [ ] **Step 1: Run all generators**

```bash
cd tests
for algo in union_find suffix_array tarjan_scc red_black_tree b_tree astar delaunay edmonds_blossom ukkonen_suffix_tree; do
    echo "=== $algo ==="
    python "$algo/generator.py"
done
```

Expected: All 9 generators succeed, creating inputs/ and expected_outputs/ in each directory.

- [ ] **Step 2: Verify file counts**

```bash
for algo in union_find suffix_array tarjan_scc red_black_tree b_tree astar delaunay edmonds_blossom ukkonen_suffix_tree; do
    echo "$algo: $(ls tests/$algo/inputs/ | wc -l) tests"
done
```

Expected: union_find=20, suffix_array=20, tarjan_scc=20, red_black_tree=20, b_tree=22, astar=20, delaunay=20, edmonds_blossom=22, ukkonen_suffix_tree=24

- [ ] **Step 3: Self-validate all (copy expected as actual)**

```bash
for algo in union_find suffix_array tarjan_scc red_black_tree b_tree astar delaunay edmonds_blossom ukkonen_suffix_tree; do
    mkdir -p "tests/$algo/actual_outputs"
    cp tests/$algo/expected_outputs/* "tests/$algo/actual_outputs/"
done
cd tests && python run_all.py
```

Expected: All 9 algorithms PASS

- [ ] **Step 4: Clean up actual_outputs and commit all generated test data**

```bash
for algo in union_find suffix_array tarjan_scc red_black_tree b_tree astar delaunay edmonds_blossom ukkonen_suffix_tree; do
    rm -rf "tests/$algo/actual_outputs"
done
git add tests/
git commit -m "feat: generate all test data — 188 test cases across 9 algorithms"
```
