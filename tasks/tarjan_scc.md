# Tarjan's Strongly Connected Components

## Problem Statement

Given a directed graph, find all strongly connected components (SCCs) using Tarjan's algorithm. A strongly connected component is a maximal subset of vertices such that every vertex in the subset is reachable from every other vertex in the subset via directed edges.

Output the SCCs in a canonical order: topological order of the condensation DAG (a DAG where each SCC is collapsed into a single node). Specifically, sink SCCs (those with no outgoing edges in the condensation) appear first. Within each SCC, nodes are sorted in ascending order. When multiple SCCs are at the same topological level (no condensation edge between them), break ties by the smallest node in each SCC.

## Invocation

    ./tarjan_scc <input_file> <output_file>

## Input Format

- Line 1: `NODES <n>` — The number of nodes (0-indexed, from `0` to `n-1`).
- Remaining lines: `EDGE <u> <v>` — A directed edge from node `u` to node `v`.

### Example Input

    NODES 6
    EDGE 0 1
    EDGE 1 2
    EDGE 2 0
    EDGE 3 4
    EDGE 4 5
    EDGE 5 3
    EDGE 2 3

## Output Format

One SCC per line. Each line contains the nodes of that SCC, sorted in ascending order, separated by spaces. Lines are ordered by topological order of the condensation DAG:

- If SCC A has a directed edge to SCC B in the condensation DAG, then SCC B appears **before** SCC A in the output (sinks first).
- Among SCCs at the same topological level (no path between them in the condensation), order by the smallest node number in each SCC (ascending).

For a graph with 0 nodes, produce no output (empty file).

### Example Output

    3 4 5
    0 1 2

**Explanation:** There are two SCCs: {0,1,2} and {3,4,5}. In the condensation DAG, {0,1,2} has an edge to {3,4,5} (via edge 2→3). Therefore {3,4,5} is the sink and appears first.

## Algorithm Requirements

### Tarjan's Algorithm

Tarjan's algorithm finds all SCCs in a single depth-first search (DFS):

1. Maintain a stack and two arrays: `disc` (discovery time) and `low` (lowest reachable discovery time).
2. Initialize a global timer at 0.
3. For each unvisited node, start a DFS:
   - Assign the current timer to both `disc[v]` and `low[v]`, then increment the timer.
   - Push `v` onto the stack and mark it as on-stack.
   - For each neighbor `w` of `v`:
     - If `w` is unvisited, recurse on `w`, then update `low[v] = min(low[v], low[w])`.
     - If `w` is on the stack, update `low[v] = min(low[v], disc[w])`.
   - After processing all neighbors, if `low[v] == disc[v]`, then `v` is the root of an SCC. Pop nodes from the stack until `v` is popped — all popped nodes form one SCC.

### Canonical Ordering

After finding all SCCs, they must be output in the canonical order described above. To achieve this:

1. Build the condensation DAG: for each edge `(u, v)` in the original graph where `u` and `v` belong to different SCCs, add an edge from SCC(u) to SCC(v) in the condensation.
2. Perform a topological sort on the condensation DAG with tie-breaking: among SCCs with in-degree 0 (ready to output), always pick the one whose smallest member node is smallest.
3. Reverse the topological order so sinks come first. Specifically, process the reversed condensation (reverse all edges) using Kahn's algorithm with a min-heap keyed by the smallest node in each SCC.

### Handling Self-Loops

A self-loop (edge from a node to itself) makes that single node an SCC of size 1 with a self-loop. It does not affect the algorithm — the self-loop is simply one of the edges considered during DFS.

## Edge Cases

- 0 nodes: no output.
- Single node with no edges: one SCC containing just that node.
- Single node with self-loop: one SCC containing just that node.
- Fully connected graph (complete directed graph): all nodes in one SCC.
- DAG (no cycles): every node is its own SCC, output in reverse topological order (sinks first).
- Disconnected graph: each connected component is processed independently.
- Nested/overlapping cycles that share nodes: they merge into a single SCC.

## Validation Mode

**Exact (canonical)**. The canonical ordering (internal sort + topological order with tie-breaking) makes the output unique. The validator checks exact string match.

## Test Data

- Inputs: `tests/tarjan_scc/inputs/`
- Expected outputs: `tests/tarjan_scc/expected_outputs/`

20 test cases covering: single node (with and without self-loop), two-node cases (no edge, one edge, cycle), simple 3-node cycle, two separate cycles, two cycles with bridge, linear chain, complete graph, large cycle, DAG, nested cycles, self-loop with connections, disconnected components, star graphs (outward and inward), figure-8 topology, medium stress (50 nodes), and empty graph.
