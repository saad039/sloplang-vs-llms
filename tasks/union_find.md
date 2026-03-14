# Union-Find (Disjoint Set with Path Compression)

## Problem Statement

Implement a Union-Find (Disjoint Set Union) data structure with path compression and union by rank. The data structure manages a collection of disjoint sets over a fixed universe of elements numbered `0` to `n-1`. It supports merging two sets and querying whether two elements belong to the same set, as well as counting the number of distinct sets.

## Invocation

    ./union_find <input_file> <output_file>

## Input Format

- Line 1: `ELEMENTS <n>` — The number of elements (0-indexed, from `0` to `n-1`). Initially, each element is in its own singleton set.
- Remaining lines: Operations, one per line:
  - `UNION <x> <y>` — Merge the sets containing elements `x` and `y`. If they are already in the same set, do nothing. Normally produces no output. However, if either `x` or `y` is out of range (negative or >= n), output `ERROR`.
  - `CONNECTED <x> <y>` — Query whether `x` and `y` are in the same set. Produces one line of output. If either `x` or `y` is out of range, output `ERROR`.
  - `COUNT` — Query the current number of distinct sets. Produces one line of output.

### Example Input

    ELEMENTS 8
    UNION 0 1
    UNION 2 3
    UNION 0 2
    CONNECTED 0 3
    CONNECTED 0 5
    COUNT

## Output Format

One line per query operation:

- `CONNECTED <x> <y>` outputs `TRUE` if `x` and `y` are in the same set, `FALSE` if not, or `ERROR` if either index is out of range.
- `COUNT` outputs the number of distinct sets as an integer.
- `UNION <x> <y>` normally produces no output, but outputs `ERROR` if either index is out of range.

### Example Output

    TRUE
    FALSE
    5

**Explanation:** After UNION 0 1, UNION 2 3, UNION 0 2: elements {0,1,2,3} are in one set. CONNECTED 0 3 is TRUE. CONNECTED 0 5 is FALSE (5 is in its own set). COUNT = 5 (sets: {0,1,2,3}, {4}, {5}, {6}, {7}).

## Algorithm Requirements

### Data Structure

Each element has a parent pointer and a rank:

- **Parent array**: `parent[i]` points to the parent of element `i`. Initially, `parent[i] = i` (each element is its own root).
- **Rank array**: `rank[i]` is an upper bound on the height of the subtree rooted at `i`. Initially, `rank[i] = 0`.

### Find (with Path Compression)

To find the representative (root) of the set containing element `x`:

1. Follow parent pointers from `x` until reaching a root (where `parent[root] = root`).
2. **Path compression**: On the way back, set the parent of every visited node directly to the root. This flattens the tree, making future operations nearly O(1).

Path compression can be implemented recursively or iteratively (two-pass: first find root, then update all nodes on the path).

### Union (by Rank)

To merge the sets containing elements `x` and `y`:

1. Find the roots of `x` and `y`.
2. If they are the same root, do nothing (already in the same set).
3. Otherwise, attach the tree with the smaller rank under the root with the larger rank:
   - If `rank[rootX] < rank[rootY]`: `parent[rootX] = rootY`.
   - If `rank[rootX] > rank[rootY]`: `parent[rootY] = rootX`.
   - If ranks are equal: choose either (e.g., `parent[rootY] = rootX`) and increment the winner's rank by 1.

### Connected

Two elements are connected if and only if they have the same root (via Find).

### Count

The number of distinct sets equals the number of elements whose parent is themselves (roots). This can be tracked with a counter: start at `n`, decrement by 1 each time a UNION actually merges two different sets.

## Edge Cases

- 0 elements (`ELEMENTS 0`): COUNT returns `0`. No UNION or CONNECTED operations are valid (any would reference out-of-range elements and produce `ERROR`).
- 1 element: COUNT returns `1`. UNION 0 0 is a no-op (same element).
- UNION of two already-connected elements: no-op, no output.
- Out-of-range indices in CONNECTED or UNION: output `ERROR`. For UNION, this is an exception to the normal no-output rule — out-of-range UNION produces `ERROR`.
- Large chains of UNION operations: path compression ensures near-constant time per operation.

## Validation Mode

**Exact**. CONNECTED and COUNT have unique correct answers. Output must match exactly.

## Test Data

- Inputs: `tests/union_find/inputs/`
- Expected outputs: `tests/union_find/expected_outputs/`

20 test cases covering: single element, no-union connectivity check, basic union, self-union, redundant union, transitive connectivity via chain, separate components, component merging, union-all-into-one, interleaved union and count, zero elements, large linear chain (100 elements), star pattern (100 elements), two large components merged, out-of-range error handling, alternating union pattern, 1000-element random stress, all-connected-before-union, count after every union, and repeated same-pair union.
