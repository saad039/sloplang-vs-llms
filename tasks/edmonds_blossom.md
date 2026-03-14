# Edmonds' Blossom Algorithm (Maximum Matching)

## Problem Statement

Given an undirected graph, find a maximum cardinality matching — the largest set of edges such that no two edges share a vertex. The algorithm must handle general graphs, including those with odd-length cycles (blossoms), not just bipartite graphs.

## Invocation

    ./edmonds_blossom <input_file> <output_file>

## Input Format

- Line 1: `NODES <n>` — The number of nodes (0-indexed, from `0` to `n-1`).
- Remaining lines: `EDGE <u> <v>` — An undirected edge between nodes `u` and `v`.

### Example Input

    NODES 6
    EDGE 0 1
    EDGE 1 2
    EDGE 2 3
    EDGE 3 4
    EDGE 4 5
    EDGE 5 0

## Output Format

- Line 1: The matching size (number of matched edges) as an integer.
- Remaining lines: The matched edges, one per line, formatted as `u v` where `u < v`. Edges are sorted lexicographically (first by `u`, then by `v`).

For a graph with 0 nodes or no edges, the matching size is `0` with no edge lines following.

### Example Output

    3
    0 1
    2 3
    4 5

## Algorithm Requirements

### Why Edmonds' Blossom

Simple augmenting-path algorithms (like the Hopcroft-Karp algorithm for bipartite graphs) fail on general graphs because odd-length cycles create ambiguity about which vertices are "free." Edmonds' blossom algorithm resolves this by detecting and contracting odd cycles (blossoms) into single pseudo-nodes, then searching for augmenting paths in the contracted graph.

### Core Concepts

**Matching**: A set of edges with no shared vertices. A vertex is **matched** if it is an endpoint of a matched edge, otherwise it is **exposed** (free).

**Augmenting path**: A path that starts and ends at exposed vertices and alternates between unmatched and matched edges. If an augmenting path exists, the matching can be increased by one edge by flipping matched/unmatched status along the path.

**Blossom**: An odd-length cycle (2k+1 edges) where exactly k edges are in the matching. The key insight is that a blossom can be contracted to a single vertex without affecting the existence of augmenting paths.

### Algorithm Steps

1. Start with an empty matching (or any valid matching as initialization).
2. Repeat until no augmenting path is found:
   a. For each exposed vertex, try to find an augmenting path by BFS/DFS:
      - Build an alternating tree rooted at the exposed vertex.
      - Edges in the tree alternate between unmatched and matched.
      - At each step, from the current vertex:
        - Follow an unmatched edge to a neighbor.
        - If the neighbor is exposed, an augmenting path is found — augment the matching.
        - If the neighbor is matched, follow the matched edge to the neighbor's mate and continue.
        - If the neighbor is already in the alternating tree, an odd cycle (blossom) is detected.
   b. When a blossom is detected:
      - Identify the blossom cycle by tracing back to the lowest common ancestor in the alternating tree.
      - Contract the blossom into a single pseudo-node, preserving all edges and the matching state.
      - Continue the search from the contracted graph.
   c. When an augmenting path is found in the contracted graph:
      - Expand (lift) the path back to the original graph by reversing blossom contractions.
      - Augment the matching along the lifted path.
3. When no more augmenting paths exist, the current matching is maximum (by Berge's theorem).

### Blossom Contraction

When a blossom (odd cycle) is found:
- Replace all vertices in the cycle with a single pseudo-node.
- All edges from outside the blossom to any vertex in the blossom become edges to the pseudo-node.
- The matched edge within the blossom that connects to the rest of the alternating tree is preserved.

### Blossom Expansion (Lifting)

When augmenting through a contracted blossom:
- Expand the blossom back into its constituent vertices.
- Route the augmenting path through the blossom such that one vertex becomes exposed (the one connecting to the augmenting path from outside) and the rest are matched within the cycle.
- The path through the blossom follows the shorter alternating walk to maintain alternation.

### Complexity

Edmonds' algorithm runs in O(V^3) time in its classic formulation, or O(V * E) with careful implementation. For the test suite sizes (up to 30 nodes), any correct implementation will suffice.

## Edge Cases

- 0 nodes: matching size is 0, no edges output.
- 1 node, no edges: matching size is 0.
- 2 nodes, 1 edge: matching size is 1.
- Triangle (3-cycle): maximum matching is 1 (only one edge can be in the matching since all three vertices are pairwise adjacent).
- Pentagon (5-cycle): maximum matching is 2.
- Complete graph K4: perfect matching of size 2.
- Complete graph K5: maximum matching of size 2.
- Petersen graph (10 nodes, 15 edges): maximum matching of size 5.
- Disconnected components: match each component independently.
- Star graph (1 center, k leaves): maximum matching is 1.
- Isolated nodes: remain unmatched.
- Bipartite graphs: the blossom algorithm works correctly on bipartite graphs too, though simpler algorithms exist for this case.

## Validation Mode

**Semantic**. The validator checks:

1. The matching size equals the maximum matching size (computed independently).
2. No two matched edges share a vertex.
3. Every matched edge exists in the input graph.

Multiple maximum matchings may exist — any one of them is accepted, as long as the size is correct and the matching is valid.

## Test Data

- Inputs: `tests/edmonds_blossom/inputs/`
- Expected outputs: `tests/edmonds_blossom/expected_outputs/`

22 test cases covering: trivial (2 nodes, 1 edge), single node, empty graph, path, K(2,2), K(3,3), triangle, pentagon, triangle with pendant edge, nested blossom, two connected triangles, K5, K4, Petersen graph, disconnected components, 7-cycle, barbell graph, isolated nodes, star graph, 30-node random graph, bipartite long augmenting path, and blossom contraction test.
