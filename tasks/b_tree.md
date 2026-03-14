# B-Tree

## Problem Statement

Implement a B-Tree of configurable minimum degree `t` supporting insertion, deletion, search, and in-order traversal. The B-Tree must maintain the following structural properties at all times:

1. Every node has at most `2t - 1` keys.
2. Every non-root internal node has at least `t - 1` keys.
3. The root has at least 1 key (when the tree is non-empty).
4. All leaves are at the same depth.
5. Keys within each node are stored in sorted ascending order.
6. An internal node with `k` keys has exactly `k + 1` children.

Duplicate keys are not allowed. Inserting an existing key is a no-op. Deleting a non-existent key is a no-op.

## Invocation

    ./b_tree <input_file> <output_file>

## Input Format

The first line is always `ORDER <t>` where `t` is the minimum degree (an integer >= 2). Remaining lines are operations, one per line:

- `ORDER <t>` — Declares the minimum degree. Always the first line.
- `INSERT <integer>` — Insert the key. No output.
- `DELETE <integer>` — Delete the key. No output.
- `SEARCH <integer>` — Query presence. Produces one line of output.
- `INORDER` — In-order traversal. Produces one line of output.

### Example Input

    ORDER 3
    INSERT 10
    INSERT 20
    INSERT 5
    DELETE 10
    SEARCH 20
    INORDER

## Output Format

One line per query operation:

- `SEARCH` outputs `TRUE` or `FALSE`.
- `INORDER` outputs all keys in ascending order, space-separated. Blank line if the tree is empty.

### Example Output

    TRUE
    5 20

## Algorithm Requirements

### Insertion

Use proactive splitting (split-on-the-way-down):

1. Start at the root. If the root is full (has `2t - 1` keys), split it first — this is the only operation that increases tree height.
2. Walk down toward the correct leaf. At each internal node, if the child you would descend into is full, split that child before descending. This guarantees you never need to split after insertion.
3. Once at a non-full leaf, insert the key in sorted position.

Splitting a node: take the median key, promote it to the parent, and divide the remaining keys into two nodes of `t - 1` keys each. Redistribute children accordingly.

### Deletion

Deletion from a B-Tree is more involved. The key may be in a leaf or an internal node:

**If the key is in a leaf:**
- Simply remove it. If the leaf now has fewer than `t - 1` keys (underflow), fix it.

**If the key is in an internal node:**
- Replace the key with either its in-order predecessor (largest key in the left child subtree) or its in-order successor (smallest key in the right child subtree). Then delete that predecessor/successor from the child, which is always in a leaf. Both strategies are acceptable — the validator checks only observable output, not which strategy is used.

**Fixing underflow** (a node has fewer than `t - 1` keys after deletion):
- **Borrow from sibling**: If an adjacent sibling has more than `t - 1` keys, rotate a key through the parent — take the separator key from the parent, replace it with a key from the sibling, and move the appropriate child pointer.
- **Merge with sibling**: If no adjacent sibling can spare a key, merge the node with a sibling and the separator key from the parent. This reduces the parent's key count by one, potentially causing cascading underflow up to the root. If the root becomes empty, the merged node becomes the new root (tree height decreases).

### Search

Start at the root. At each node, search the keys (linear or binary search). If found, return true. If not found and the node is a leaf, return false. Otherwise, descend into the appropriate child.

### In-Order Traversal

Recursively visit: for each key index `i` in a node, first visit child `i`, then output key `i`. After all keys, visit the last child. This produces keys in ascending order.

## Edge Cases

- Empty tree: `SEARCH` returns `FALSE`, `INORDER` outputs blank line, `DELETE` is a no-op.
- Minimum degree `t = 2` creates a 2-3-4 tree (nodes hold 1–3 keys).
- Large degree (e.g., `t = 50`): nodes are wide, splits are rare.
- Sequential ascending or descending inserts cause cascading splits.
- Duplicate inserts: no-op.

## Validation Mode

**Semantic**. The validator replays operations against a reference sorted structure and checks `SEARCH` and `INORDER` results. It does not enforce a specific deletion strategy (predecessor vs. successor) — only the observable behavior matters.

## Test Data

- Inputs: `tests/b_tree/inputs/`
- Expected outputs: `tests/b_tree/expected_outputs/`

22 test cases covering: single insert, root fill, root split (t=2 and t=3), cascading splits (ascending and descending), leaf deletion with and without underflow, borrow from left/right sibling, merge with sibling, cascading merge to root, internal node deletion, empty-tree operations, large-degree stress, interleaved operations, and duplicate handling.
