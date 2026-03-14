# Sloplang Algorithm Stress Test

Can an LLM implement non-trivial algorithms in a programming language it has never seen before?

This repo is that experiment. **Claude Opus 4** was given 9 algorithm task specs, the Sloplang reference book, and asked to implement each one from scratch. The experiment was run twice: once without access to the transpiler (blind implementation), and once with the transpiler available as a compile-check oracle. The results show that transpiler feedback is the difference between 33% and 100% compilation rate.

## What is Sloplang?

[Sloplang](https://github.com/saad039/sloplang) is an stupid programming language that transpiles to Go. It is not present in any training data. Key traits:

- **Everything is an array.** Numbers are `[42]`, strings are `"hello"`, booleans are `[1]` (true) and `[]` (false). No primitives.
- **All operators are symbolic.** No methods or dot notation. Length is `# arr`, map lookup is `map @ key`.
- **Functions are not first-class.** You can define and call them, but not pass them as values.
- **No command-line args.** I/O is strictly stdin/stdout (`<|` and `|>`).

The transpiler (`./slop`) compiles `.slop` files to Go and executes them in one step.

## The 9 Algorithms

| # | Algorithm | Complexity |
|---|---|---|
| 1 | A* Pathfinding | Grid search with diagonal movement and corner-cutting rules |
| 2 | B-Tree | Order-t balanced tree with insert, delete, search, inorder |
| 3 | Delaunay Triangulation | Incremental construction with circumcircle tests |
| 4 | Edmonds' Blossom | Maximum matching in general graphs with blossom contraction |
| 5 | Red-Black Tree | Self-balancing BST with insert, delete, search, inorder |
| 6 | Suffix Array | SA-IS construction with LCP array, search, and count |
| 7 | Tarjan's SCC | Strongly connected components with topological ordering |
| 8 | Ukkonen's Suffix Tree | Online construction with search, count, LRS, and LCS |
| 9 | Union-Find | Disjoint set with union by rank and path compression |

## Experiment Setup

The model was given three resources in both scenarios: the Sloplang language book (`book/`), a curated FAQ (`FAQ.md`) covering syntax, semantics, common pitfalls, and idiomatic patterns, and a task spec for each algorithm (`tasks/`). Test cases were hidden — solutions were written purely from the task descriptions. The model could not ask clarification questions; language ambiguities had to be resolved from the book and FAQ alone.

Each solution had to be fully self-contained (no shared code between algorithms) and go through a mandatory self-review where a separate agent verified the code against the book and task spec, fixing issues until the review passed clean.

The experiment was run under two scenarios:

### Scenario 1: Without Transpiler (blind)

The model had no way to check whether its code would compile. It read the book and FAQ, then dispatched all 9 implementations in parallel via subagents. Each subagent read the task spec, planned the implementation, wrote the `.slop` file, and ran a self-review — all without any compilation feedback. Syntax errors could not be caught or corrected.

### Scenario 2: With Transpiler (iterative feedback)

The model had access to the transpiler binary (`./slop`). This changed the workflow significantly. Beyond just checking for compilation errors, the model used the transpiler to **run its programs on synthetic test data it crafted itself**. For example, it would construct small inputs by hand (e.g., a 5-node graph for Tarjan's SCC, a 3x3 grid for A*, basic insert/delete/search sequences for trees) and pipe them into `./slop solution_with_harness/<algo>.slop` to verify the output looked correct. When the output was wrong, it would debug and fix the code before moving on. This closed-loop cycle of write, compile, test with synthetic data, and fix was the key difference — not just syntax correction, but behavioral verification.

## Results

### Without Transpiler (blind)

The model wrote all 9 solutions using the language book and FAQ alone — no compilation feedback.

| Algorithm | Compiled | Tests Passed |
|---|---|---|
| A* Pathfinding | Yes | 20/20 |
| B-Tree | Yes | 22/22 |
| Delaunay Triangulation | No | — |
| Edmonds' Blossom | Yes | 22/22 |
| Red-Black Tree | No | — |
| Suffix Array | No | — |
| Tarjan's SCC | No | — |
| Ukkonen's Suffix Tree | No | — |
| Union-Find | No | — |
| **Total** | **3/9 compiled** | **64/64 (on compiled)** |

6 out of 9 solutions failed to compile. The errors were all `undefined` variable issues — the model used Sloplang syntax patterns that don't exist (e.g., multi-assignment, scoping constructs the language doesn't support). Notably, every solution that did compile passed all its tests.

### With Transpiler (iterative feedback)

The model could now run `./slop <file>` after each edit and fix compilation errors before moving on.

| Algorithm | Compiled | Tests Passed |
|---|---|---|
| A* Pathfinding | Yes | 20/20 |
| B-Tree | Yes | 22/22 |
| Delaunay Triangulation | Yes | 20/20 |
| Edmonds' Blossom | Yes | 16/22 |
| Red-Black Tree | Yes | 20/20 |
| Suffix Array | Yes | 20/20 |
| Tarjan's SCC | Yes | 20/20 |
| Ukkonen's Suffix Tree | Yes | 24/24 |
| Union-Find | Yes | 20/20 |
| **Total** | **9/9 compiled** | **182/188 (96.8%)** |

All 9 solutions compile. 8 of 9 pass every test case. Edmonds' Blossom has 6 failures from an index-out-of-bounds runtime error triggered by specific graph structures during blossom contraction.

### Comparison

| Metric | Without Transpiler | With Transpiler |
|---|---|---|
| Compilation rate | 3/9 (33%) | 9/9 (100%) |
| Test pass rate (compiled only) | 64/64 (100%) | 182/188 (96.8%) |
| Test pass rate (all algos) | 64/188 (34%) | 182/188 (96.8%) |
| Perfect scores (all cases pass) | 3/9 | 8/9 |

The transpiler feedback loop raised the compilation rate from 33% to 100%. The model's algorithm logic was strong in both scenarios — every solution that compiled without the transpiler also passed all tests — but without compilation feedback, the model couldn't self-correct its Sloplang syntax errors.

Edmonds' Blossom is an interesting case: it passed 22/22 without the transpiler but only 16/22 with it. The two runs produced different implementations (the model rewrote solutions from scratch for the with-transpiler run), and the second version introduced a runtime bug in blossom contraction that the first version avoided.

## Setup

**Prerequisites:** Go 1.16+ (for the transpiler), Python 3.10+ with a venv for test validation.

```bash
# Install test dependencies
cd tests && python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
deactivate && cd ..

# Run the with-transpiler test suite
./results_with_harness.sh
# Results written to results_with_harness.log

# Run the without-transpiler test suite
./run_tests.sh
# Results written to results.log
```

The test suite compiles each `.slop` solution, runs it against all test inputs with a 30-second timeout, then validates outputs using reference implementations (networkx, scipy, sortedcontainers).


## Validation Approach

Not all algorithms have a single correct output. The test suite uses two validation strategies:

- **Exact match:** Suffix Array, Union-Find, Ukkonen's Suffix Tree — deterministic outputs compared line-by-line.
- **Semantic validation:** A\*, B-Tree, Delaunay, Edmonds' Blossom, Red-Black Tree, Tarjan's SCC — outputs are checked for correctness properties (optimal path cost, valid matching, Delaunay circumcircle property, topological order) using reference libraries (networkx, scipy, sortedcontainers).

## Repo Structure

```
tasks/                          # Algorithm specifications (input format, edge cases)
book/                           # Sloplang language reference
FAQ.md                          # Comprehensive language Q&A (provided in both runs)
solution/                       # Solutions from the without-transpiler run
solution_with_harness/          # Solutions from the with-transpiler run
tests/                          # Test inputs, expected outputs, validators
  <algo>/inputs/                # Test input files (20-24 per algorithm)
  <algo>/expected_outputs/      # Reference outputs
  <algo>/actual_outputs/        # Outputs from without-transpiler solutions
  <algo>/actual_outputs_with_harness/  # Outputs from with-transpiler solutions
  <algo>/validator.py           # Per-algorithm validation
  common.py                     # Shared validation utilities
  run_all.py                    # Run all validators
run_tests.sh                    # Without-transpiler test harness
results.log                     # Without-transpiler results
results_with_harness.sh         # With-transpiler test harness
results_with_harness.log        # With-transpiler results
```
