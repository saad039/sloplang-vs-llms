# Algorithm Stress Test Suite — Design Specification

**Date:** 2026-03-14
**Purpose:** Stress-test Sloplang by implementing 9 complex algorithms, validated against Python OSS libraries.

---

## 1. Overall Architecture

### Approach: Generate-then-Validate

For each algorithm:
- A Python **generator** script creates test cases (inputs + expected outputs) using OSS libraries
- A Python **validator** script compares Sloplang's actual output against expected output (exact match or semantic validation)

### Directory Structure

```
sloplang-test/
├── tests/
│   ├── red_black_tree/
│   │   ├── generator.py
│   │   ├── validator.py
│   │   ├── inputs/
│   │   └── expected_outputs/
│   ├── b_tree/
│   ├── suffix_array/
│   ├── tarjan_scc/
│   ├── astar/
│   ├── delaunay/
│   ├── union_find/
│   ├── edmonds_blossom/
│   ├── ukkonen_suffix_tree/
│   └── run_all.py
├── sloplang_src/
│   ├── red_black_tree.slop
│   ├── b_tree.slop
│   ├── suffix_array.slop
│   ├── tarjan_scc.slop
│   ├── astar.slop
│   ├── delaunay.slop
│   ├── union_find.slop
│   ├── edmonds_blossom.slop
│   └── ukkonen_suffix_tree.slop
└── docs/superpowers/specs/
```

### Validation Modes

| Algorithm | Mode | Reason |
|-----------|------|--------|
| Red-Black Tree | Semantic | Multiple valid tree shapes |
| B-Tree | Semantic | Tree shape depends on split strategy |
| Suffix Array | Exact | SA and LCP are unique |
| Tarjan's SCC | Exact (canonical) | SCCs sorted + topological order |
| A* Pathfinding | Semantic | Multiple shortest paths |
| Delaunay Triangulation | Semantic | Multiple valid triangulations for co-circular points |
| Union-Find | Exact | CONNECTED/COUNT have unique answers |
| Edmonds' Blossom | Semantic | Multiple maximum matchings |
| Ukkonen's Suffix Tree | Exact (lexicographic tie-breaking) | Queries have unique answers |

### Python Libraries

| Algorithm | Library |
|-----------|---------|
| Red-Black Tree | `sortedcontainers` + manual RB-property checks |
| B-Tree | Custom B-Tree implementation + `sortedcontainers` for validation |
| Suffix Array | Built-in Python `sorted()` on suffixes for SA; Kasai's algorithm for LCP |
| Tarjan's SCC | `networkx` (`strongly_connected_components` + `condensation` for topological ordering) |
| A* Pathfinding | `networkx` or manual A* |
| Delaunay Triangulation | `scipy.spatial.Delaunay` |
| Union-Find | `networkx.utils.union_find` |
| Edmonds' Blossom | `networkx.max_weight_matching(G, maxcardinality=True)` |
| Ukkonen's Suffix Tree | `suffix_trees` (STree) |

### Float Comparison

A* and Delaunay validators use epsilon = 1e-6 for float comparisons.

### I/O Convention

- All inputs and outputs are **plain text files**
- Sloplang implementations are **function-based** (not CLI). The main function reads input files, calls algorithm functions, writes output files.
- Sloplang transpiles to Go. Each algorithm is compiled to a Go binary and invoked as: `./algorithm <input_file> <output_file>`
- **Overlapping pattern matching**: COUNT operations count all occurrences including overlapping ones (e.g., `aa` in `aaaa` = 3)
- **Empty/boundary output convention**: When an operation produces an empty result (empty INORDER, empty suffix array, empty LRS), output a blank line. For operations on empty structures (SEARCH on empty tree), normal TRUE/FALSE output applies.
- **Error handling for invalid operations**: Query operations on out-of-range elements (e.g., CONNECTED on non-existent element) output `ERROR`. Mutation operations on out-of-range elements (e.g., UNION on non-existent element) also output `ERROR` (exception to the normal no-output rule for mutations). This applies to Union-Find and any algorithm where index bounds can be violated.

---

## 2. Red-Black Tree

### Problem Statement

Implement a Red-Black Tree supporting insertion, deletion, search, and in-order traversal. The tree must maintain all 5 RB properties after every operation:
1. Every node is red or black
2. Root is black
3. All leaves (NIL) are black
4. Red nodes have only black children
5. Every path from a node to its descendant NILs has the same black-height

### Input Format

```
INSERT 10
INSERT 20
INSERT 30
DELETE 20
SEARCH 10
SEARCH 20
INORDER
```

One operation per line. Operations: `INSERT <int>`, `DELETE <int>`, `SEARCH <int>`, `INORDER`.

### Output Format

One line per query operation:
- `SEARCH x` → `TRUE` or `FALSE`
- `INORDER` → space-separated sorted values

No output for INSERT/DELETE.

### Validation: Semantic

The validator replays operations using Python's own sorted structure and checks:
- SEARCH results match
- INORDER produces correct sorted set

### Test Cases

| # | Case | Purpose |
|---|------|---------|
| 01 | Insert single element | Minimal tree, root must be black |
| 02 | Insert 3 ascending values | Forces left rotation |
| 03 | Insert 3 descending values | Forces right rotation |
| 04 | Insert causing uncle-is-red recolor | Red uncle case — recolor, no rotation |
| 05 | Insert causing uncle-is-black, triangle case | Left-right or right-left rotation |
| 06 | Insert causing uncle-is-black, line case | Single rotation |
| 07 | Delete red leaf | Simple removal, no fixup |
| 08 | Delete black leaf (sibling red) | Case 1 of delete fixup |
| 09 | Delete black leaf (sibling black, both children black) | Case 2 — recolor |
| 10 | Delete black leaf (sibling black, far child red) | Case 4 — rotation |
| 11 | Delete black leaf (sibling black, near child red) | Case 3 → Case 4 |
| 12 | Delete root of 1-element tree | Empty tree |
| 13 | Delete node with two children | Successor/predecessor swap |
| 14 | Insert + delete all → empty tree | Full lifecycle |
| 15 | Insert 100 random values, delete 50, INORDER | Medium stress |
| 16 | Insert duplicate values (if disallowed, test no-op or error) | Duplicate handling |
| 17 | Search on empty tree | Boundary |
| 18 | Delete from empty tree | Boundary |
| 19 | Delete non-existent key | No-op |
| 20 | Interleaved insert/delete/search/inorder | Mixed operations |

---

## 3. B-Tree

### Problem Statement

Implement a B-Tree of configurable minimum degree `t` supporting insertion, deletion, search, and in-order traversal. Properties:
1. Every node has at most `2t - 1` keys
2. Every non-root node has at least `t - 1` keys
3. Root has at least 1 key (if non-empty)
4. All leaves at same depth
5. Keys within each node are sorted

### Input Format

```
ORDER 3
INSERT 10
INSERT 20
INSERT 5
DELETE 10
SEARCH 20
INORDER
```

First line: `ORDER t`. Remaining: `INSERT <int>`, `DELETE <int>`, `SEARCH <int>`, `INORDER`.

### Output Format

- `SEARCH x` → `TRUE` or `FALSE`
- `INORDER` → space-separated sorted values

### Validation: Semantic

Validator replays operations with its own B-Tree and checks SEARCH/INORDER results. The validator does not enforce a specific predecessor vs. successor strategy for internal node deletion — it only checks observable output (SEARCH/INORDER correctness). Test inputs 12 and 13 are constructed with specific key configurations that force one strategy or the other, but validation remains semantic.

### Test Cases

| # | Case | Order | Purpose |
|---|------|-------|---------|
| 01 | Insert single element | 2 | Minimal tree |
| 02 | Insert `2t-1` keys (fill root) | 2 | Root at max capacity, no split yet |
| 03 | Insert `2t` keys (trigger root split) | 2 | First split, tree grows a level |
| 04 | Insert `2t` keys (trigger root split) | 3 | Split with larger node capacity |
| 05 | Sequential ascending inserts causing cascading splits | 2 | Right-biased growth |
| 06 | Sequential descending inserts causing cascading splits | 2 | Left-biased growth |
| 07 | Delete key from leaf (leaf has > t-1 keys) | 2 | Simple removal, no underflow |
| 08 | Delete key from leaf causing underflow, borrow from left sibling | 2 | Left rotation/borrow |
| 09 | Delete key from leaf causing underflow, borrow from right sibling | 2 | Right rotation/borrow |
| 10 | Delete key from leaf causing underflow, merge with sibling | 2 | Merge, parent loses separator |
| 11 | Delete causing cascading merge up to root | 2 | Tree shrinks a level |
| 12 | Delete from internal node (predecessor replacement) | 2 | Swap with in-order predecessor |
| 13 | Delete from internal node (successor replacement) | 2 | Swap with in-order successor |
| 14 | Delete from internal node where predecessor child has exactly t-1 keys | 2 | Must merge before swapping |
| 15 | Search in empty tree | 3 | Boundary |
| 16 | Delete from empty tree | 3 | Boundary |
| 17 | Delete non-existent key | 2 | No-op |
| 18 | Insert and delete all keys → empty tree | 2 | Full lifecycle |
| 19 | Large order (t=50), insert 200 keys, delete 100 | 50 | Stress with wide nodes |
| 20 | Interleaved insert/delete/search/inorder | 3 | Mixed operations |
| 21 | Insert duplicate keys | 2 | Duplicate handling |
| 22 | All operations on order 2 (2-3-4 tree) | 2 | Minimum degree edge cases |

---

## 4. Suffix Array

### Problem Statement

Build a suffix array and LCP (Longest Common Prefix) array from a string. Support pattern search and occurrence counting via binary search on the suffix array.

### Input Format

```
BUILD bananabanana
SEARCH ana
COUNT an
SEARCH xyz
```

First line: `BUILD <string>`. Remaining: `SEARCH <pattern>`, `COUNT <pattern>`.

### Output Format

- After `BUILD`: two lines — suffix array as space-separated indices, then LCP array as space-separated values. LCP array has length `n` where `LCP[0] = 0` (Kasai convention). For empty string, output two blank lines.
- `SEARCH <pattern>` → `TRUE` or `FALSE`. Empty pattern returns `TRUE`.
- `COUNT <pattern>` → integer. Empty pattern returns `n` (length of string). Counts include overlapping occurrences.

### Validation: Exact

Suffix array and LCP array are unique. SEARCH/COUNT have unique answers.

### Test Cases

| # | Case | Purpose |
|---|------|---------|
| 01 | Single character `a` | Minimal input |
| 02 | Empty string | Boundary |
| 03 | All same characters `aaaa` | Every suffix shares long prefixes |
| 04 | `banana` | Classic example |
| 05 | `abcabc` | Repeating pattern |
| 06 | Two characters alternating `ababab` | Regular pattern |
| 07 | Reverse sorted `dcba` | No shared prefixes |
| 08 | Already sorted `abcd` | SA = [0,1,2,3] |
| 09 | Palindrome `abacaba` | Symmetric structure |
| 10 | Long repeated substring `abcabcabcabc` | High LCP values |
| 11 | Single unique char at end `aaaaab` | Forces distinct suffixes |
| 12 | Search for full string | Pattern = entire input |
| 13 | Search for single char present | Minimal match |
| 14 | Search for single char absent | Minimal non-match |
| 15 | Count pattern with overlapping occurrences: `aaa`, count `aa` | Overlapping matches |
| 16 | Search for pattern longer than string | Always FALSE |
| 17 | String of length 1000, repeated `ab` | Medium stress |
| 18 | Search for empty pattern | Boundary |
| 19 | All distinct characters `abcdefghij` | No repeated substrings |
| 20 | `mississippi` | Classic with many repeated substrings |

---

## 5. Tarjan's Strongly Connected Components

### Problem Statement

Given a directed graph, find all strongly connected components using Tarjan's algorithm. Output SCCs in topological order of the condensation DAG (if SCC A has an edge to SCC B, B appears before A), nodes sorted within each SCC.

### Input Format

```
NODES 6
EDGE 0 1
EDGE 1 2
EDGE 2 0
EDGE 3 4
EDGE 4 5
EDGE 5 3
EDGE 2 3
```

First line: `NODES n` (0-indexed). Remaining: `EDGE u v` (directed).

### Output Format

One SCC per line, nodes space-separated and sorted ascending. Lines in topological order of the condensation DAG (sink SCCs first — if SCC A has an edge to SCC B, B appears before A).

```
3 4 5
0 1 2
```

### Validation: Exact (Canonical)

SCCs sorted internally + topological order gives unique output. Validator uses `networkx.strongly_connected_components` for SCC membership and `networkx.condensation` to build the condensation DAG for verifying topological order.

### Test Cases

| # | Case | Purpose |
|---|------|---------|
| 01 | Single node, no edges | One trivial SCC |
| 02 | Single node, self-loop | SCC = {0} |
| 03 | Two nodes, no edges | Two singleton SCCs |
| 04 | Two nodes, one edge 0→1 | Two singletons |
| 05 | Two nodes, cycle 0→1, 1→0 | One SCC of size 2 |
| 06 | Simple 3-node cycle | One SCC |
| 07 | Two separate 3-node cycles | Two independent SCCs |
| 08 | Two cycles connected by bridge | Two SCCs, topological ordering matters |
| 09 | Linear chain 0→1→2→3→4 | All singletons |
| 10 | Complete graph on 4 nodes | One SCC |
| 11 | All nodes in one SCC (large cycle) | One big SCC |
| 12 | DAG (no cycles) | All singletons, topological order |
| 13 | Nested cycles sharing nodes | Merged into one SCC |
| 14 | Node with self-loop + connections | Self-loop handling |
| 15 | Disconnected graph | Multiple isolated SCCs |
| 16 | Star graph (edges outward) | All singletons |
| 17 | Star graph (edges inward) | All singletons |
| 18 | Figure-8: two cycles sharing one node | One merged SCC |
| 19 | 50 nodes, complex mixture | Medium stress |
| 20 | Empty graph (0 nodes) | Boundary — no output |

---

## 6. A* Pathfinding

### Problem Statement

Given a 2D grid with passable (`.`) and blocked (`#`) cells, find the shortest path from start to goal using A* with 8-directional movement. Diagonal cost = sqrt(2), cardinal cost = 1. Heuristic = Euclidean distance. Corner cutting is **disallowed** — diagonal movement blocked if either adjacent cardinal cell is a wall.

### Input Format

```
ROWS 5
COLS 5
. . . # .
. # . # .
. # . . .
. . # . .
. . . . .
START 0 0
GOAL 4 4
```

Grid cells space-separated. Coordinates: `row col` (0-indexed).

### Output Format

First line: total path cost (float, 6 decimal places). For cost 0 (start = goal), output `0.000000`.
Remaining lines: path as `row col` coordinates, one per line, start to goal inclusive. When start = goal, output a single coordinate line.
If no path: `NO PATH`.

### Validation: Semantic

Validator checks:
1. Path cost matches optimal cost (within 1e-6)
2. Every step is a valid 8-directional move
3. No step lands on blocked cell
4. No diagonal move cuts corners (both adjacent cardinal cells must be passable)
5. Path starts at START, ends at GOAL

### Test Cases

| # | Case | Purpose |
|---|------|---------|
| 01 | 1x1 grid, start = goal | Trivial, cost 0 |
| 02 | 2x2 open grid, corner to corner | Diagonal move, cost sqrt(2) |
| 03 | Straight horizontal path | All cardinal moves |
| 04 | Straight vertical path | All cardinal moves |
| 05 | Diagonal path, no obstacles | All diagonal moves |
| 06 | Start surrounded by walls, no path | NO PATH |
| 07 | Goal surrounded by walls, no path | NO PATH |
| 08 | 10x10 grid with obstacles, start = goal | Cost 0, path is single coordinate (larger grid than test 01) |
| 09 | Narrow corridor (1-cell wide) | Forces specific path |
| 10 | Spiral maze | Long winding path |
| 11 | Large open field (20x20, no walls) | Many equal-cost paths |
| 12 | Diagonal blocked by adjacent wall | Corner cutting disallowed |
| 13 | Two walls forming diagonal gap — must go around | Validates no-corner-cutting rule |
| 14 | Multiple paths, same cost | Validator checks cost only |
| 15 | Nearly fully blocked grid with one narrow path | Open set stress |
| 16 | 1xN single row grid | Only left/right movement |
| 17 | Nx1 single column grid | Only up/down movement |
| 18 | Checkerboard pattern of walls | Forced zigzag |
| 19 | Start and goal adjacent | Cost 1 or sqrt(2) |
| 20 | 50x50 grid with random 30% blockage | Medium stress |

---

## 7. Delaunay Triangulation

### Problem Statement

Given a set of 2D points with floating-point coordinates, compute the Delaunay triangulation — a set of triangles such that no point lies inside the circumcircle of any triangle.

### Input Format

```
POINTS 5
0.0 0.0
1.0 0.0
0.5 1.0
0.0 1.0
1.0 1.0
```

First line: `POINTS n`. Next n lines: `x y` as floats.

### Output Format

One triangle per line: three point indices (0-indexed), sorted ascending within triangle. Triangles sorted lexicographically.

### Validation: Semantic

Validator checks:
1. All triangle indices valid
2. No duplicate triangles
3. Triangulation covers convex hull
4. Delaunay property: no point strictly inside any circumcircle (within 1e-6)

Reference: `scipy.spatial.Delaunay`.

### Test Cases

| # | Case | Purpose |
|---|------|---------|
| 01 | 3 points (single triangle) | Minimal |
| 02 | 2 points | Degenerate — empty |
| 03 | 1 point | Degenerate — empty |
| 04 | 0 points | Boundary — empty |
| 05 | 4 points forming a square | 2 triangles |
| 06 | 4 co-circular points | Either diagonal valid — semantic validator accepts both |
| 07 | 3 collinear points | Degenerate — empty |
| 08 | 5 points, 3 collinear + 2 off-line | Collinearity within larger set |
| 09 | All points collinear | Degenerate — empty |
| 10 | Regular hexagon vertices (6 points, no center) | Symmetric, 4 triangles |
| 11 | 3x3 grid | Co-circular quads |
| 12 | Point inside triangle of 3 others | 3 sub-triangles |
| 13 | Very close points (near-duplicate, 1e-10) | Numerical stability |
| 14 | Large coordinates (1e6 range) | Float precision |
| 15 | Very small spacing (1e-8) | Float precision |
| 16 | Random 50 points in unit square | Medium stress |
| 17 | Convex polygon (10-gon) | Fan triangulation |
| 18 | Cluster with one far outlier | Outlier handling |
| 19 | Duplicate points | Implementation should deduplicate before triangulating; output based on deduplicated set |
| 20 | 100 random float-coordinate points | Stress test |

---

## 8. Union-Find (Disjoint Set with Path Compression)

### Problem Statement

Implement Union-Find with path compression and union by rank. Support merging sets and querying connectivity and component count.

### Input Format

```
ELEMENTS 8
UNION 0 1
UNION 2 3
UNION 0 2
CONNECTED 0 3
CONNECTED 0 5
COUNT
```

First line: `ELEMENTS n` (elements 0 to n-1). Remaining: `UNION x y`, `CONNECTED x y`, `COUNT`.

### Output Format

One line per query:
- `CONNECTED x y` → `TRUE` or `FALSE`
- `COUNT` → integer

### Validation: Exact

CONNECTED and COUNT have unique correct answers.

### Test Cases

| # | Case | Purpose |
|---|------|---------|
| 01 | 1 element, COUNT | Single element, count = 1 |
| 02 | 2 elements, no union, CONNECTED | FALSE |
| 03 | 2 elements, union, CONNECTED | TRUE |
| 04 | Union same element with itself | No-op |
| 05 | Union already-connected elements | No-op |
| 06 | Chain unions: 0-1, 1-2, 2-3, CONNECTED 0 3 | Transitive connectivity |
| 07 | Two separate components, cross-check | FALSE |
| 08 | Merge two components, recheck | TRUE |
| 09 | Union all into one set | COUNT = 1 |
| 10 | Interleaved UNION and COUNT | Count decreases correctly |
| 11 | 0 elements (ELEMENTS 0, then COUNT) | Boundary — COUNT = 0. No UNION/CONNECTED ops in this test. |
| 12 | Large linear chain (100 elements) | Path compression stress |
| 13 | Star pattern: union 0-1, 0-2, ..., 0-99 | Union by rank stress |
| 14 | Two large components merged | Count drops by 1 |
| 15 | CONNECTED on out-of-range element | Boundary — outputs ERROR |
| 16 | Alternating union pattern | Merge trees of varying rank |
| 17 | 1000 elements, random 500 unions, 200 queries | Medium stress |
| 18 | All CONNECTED queries before any UNION | All FALSE |
| 19 | COUNT after every single UNION | Count decreases: n, n-1, ..., 1 |
| 20 | Repeated union of same pair | Idempotency |

---

## 9. Edmonds' Blossom Algorithm (Maximum Matching)

### Problem Statement

Given an undirected graph, find a maximum cardinality matching using Edmonds' Blossom algorithm. Must handle general graphs (odd cycles/blossoms) and bipartite graphs.

### Input Format

```
NODES 6
EDGE 0 1
EDGE 1 2
EDGE 2 3
EDGE 3 4
EDGE 4 5
EDGE 5 0
```

First line: `NODES n` (0-indexed). Remaining: `EDGE u v` (undirected).

### Output Format

First line: matching size.
Remaining: matched edges as `u v` with `u < v`, sorted lexicographically.

### Validation: Semantic

Validator checks:
1. Matching size equals maximum (via `networkx.max_weight_matching(G, maxcardinality=True)`)
2. No two edges share a vertex
3. Every edge exists in input graph

### Test Cases

| # | Case | Type | Purpose |
|---|------|------|---------|
| 01 | 2 nodes, 1 edge | Bipartite | Trivial, size 1 |
| 02 | 1 node, no edges | — | Empty matching |
| 03 | 0 nodes | — | Boundary |
| 04 | 3 nodes, path 0-1-2 | Bipartite | Size 1 |
| 05 | K(2,2) | Bipartite | Perfect matching, size 2 |
| 06 | K(3,3) | Bipartite | Perfect matching, size 3 |
| 07 | Triangle (3-cycle) | General | Odd cycle, size 1 |
| 08 | Pentagon (5-cycle) | General | Odd cycle, size 2 |
| 09 | Triangle with pendant edge | General | Blossom + exposed vertex |
| 10 | Nested blossom: 5-cycle with inner triangle | General | Blossom within blossom |
| 11 | Two triangles connected by edge | General | Two blossoms |
| 12 | K5 | General | Size 2 |
| 13 | K4 | General | Perfect matching, size 2 |
| 14 | Petersen graph | General | Classic hard case, size 5 |
| 15 | Disconnected: triangle + K(2,2) | Mixed | Independent matchings |
| 16 | Single long odd cycle (7 nodes) | General | Size 3 |
| 17 | Barbell: two triangles + path | General | Blossoms with bridge |
| 18 | Graph with isolated nodes | — | Isolated unmatched |
| 19 | Star graph (1 center, 5 leaves) | Bipartite | Size 1 |
| 20 | 30 nodes, ~60 random edges | General | Medium stress |
| 21 | Bipartite with long augmenting path | Bipartite | Augmenting path baseline |
| 22 | Graph requiring blossom contraction/expansion | General | Core blossom mechanics |

---

## 10. Ukkonen's Online Suffix Tree Construction

### Problem Statement

Build a suffix tree using Ukkonen's online algorithm (character by character). Support pattern search, occurrence counting, longest repeated substring (LRS), and longest common substring (LCS) with a second string via generalized suffix tree.

### Input Format

```
BUILD abcabc
SEARCH abc
SEARCH xyz
COUNT ab
LRS
LCS defabc
```

First line: `BUILD <string>`. Remaining: `SEARCH <pattern>`, `COUNT <pattern>`, `LRS`, `LCS <string2>`.

### Output Format

- `SEARCH <pattern>` → `TRUE` or `FALSE`
- `COUNT <pattern>` → integer. Empty pattern returns `n` (length of string). Counts include overlapping occurrences.
- `LRS` → longest repeated substring (lexicographically smallest if tied). Empty string if none.
- `LCS <string2>` → longest common substring (lexicographically smallest if tied). Empty string if none.

### Validation: Exact (with lexicographic tie-breaking)

All queries have unique answers with lexicographic tie-breaking for LRS/LCS.

### Test Cases

| # | Case | Purpose |
|---|------|---------|
| 01 | Single character `a` | Minimal tree |
| 02 | Empty string | Boundary |
| 03 | `aaa` — all same characters | LRS = `aa` |
| 04 | `abc` — all distinct | LRS = empty |
| 05 | `banana` | Classic example |
| 06 | `abcabc` | Repeated block, LRS = `abc` |
| 07 | Search for full string | Exact match |
| 08 | Search for empty pattern | Boundary — TRUE |
| 09 | Search for pattern longer than string | FALSE |
| 10 | COUNT single char in `aabaa` | Multiple occurrences |
| 11 | COUNT pattern not present | 0 |
| 12 | COUNT overlapping: `aa` in `aaaa` | 3 occurrences |
| 13 | LRS on palindrome `abacaba` | `aba` |
| 14 | LRS on `mississippi` | `issi` |
| 15 | LCS of `abcdef` and `xyzabc` | `abc` |
| 16 | LCS of two identical strings | Full string |
| 17 | LCS of completely disjoint strings | Empty |
| 18 | LCS overlap is single character | Single char |
| 19 | LCS of `abababab` and `babababa` | Lexicographically smallest of max length |
| 20 | String of length 500, repeated pattern | Medium stress |
| 21 | Build `aab`, search `ab`, `aa`, `aab` | Edge transitions |
| 22 | Multiple LRS candidates, same length | Lexicographic tie-break |
| 23 | Multiple LCS candidates, same length | Lexicographic tie-break |
| 24 | LCS with one empty string | Empty result |
