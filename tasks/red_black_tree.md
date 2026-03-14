# Red-Black Tree

## Problem Statement

Implement a Red-Black Tree — a self-balancing binary search tree where each node carries an extra bit of color (red or black). The tree must support insertion, deletion, search, and in-order traversal while maintaining all five Red-Black properties after every mutation:

1. Every node is either red or black.
2. The root is always black.
3. All leaves (NIL/null sentinel nodes) are black.
4. If a node is red, both of its children must be black (no two consecutive red nodes on any path).
5. Every path from any node to its descendant NIL nodes contains the same number of black nodes (black-height is uniform).

Duplicate keys are not allowed. Inserting a key that already exists is a no-op (no output, no structural change). Deleting a key that does not exist is also a no-op.

## Invocation

The compiled binary is invoked as:

    ./red_black_tree <input_file> <output_file>

The program reads the input file, processes all operations in order, and writes query results to the output file.

## Input Format

The input file contains one operation per line. There is no header — operations start on line 1.

Operations:

- `INSERT <integer>` — Insert the given integer into the tree. If the key already exists, do nothing. No output is produced.
- `DELETE <integer>` — Delete the given integer from the tree. If the key does not exist, do nothing. No output is produced.
- `SEARCH <integer>` — Check whether the given integer exists in the tree. Produces one line of output.
- `INORDER` — Perform an in-order traversal of the tree. Produces one line of output.

All values are integers (positive, negative, or zero). The input may contain any mix and ordering of these operations.

### Example Input

    INSERT 10
    INSERT 20
    INSERT 30
    DELETE 20
    SEARCH 10
    SEARCH 20
    INORDER

## Output Format

The output file contains one line per query operation (`SEARCH` or `INORDER`), in the order the queries appear in the input. `INSERT` and `DELETE` produce no output.

- `SEARCH <integer>` outputs `TRUE` if the key is present, `FALSE` if not.
- `INORDER` outputs all keys currently in the tree in ascending order, separated by single spaces. If the tree is empty, output a blank line (an empty line with no characters before the newline).

### Example Output (for the input above)

    TRUE
    FALSE
    10 30

## Algorithm Requirements

### Insertion

When inserting a new key:

1. Perform standard BST insertion — find the correct leaf position and insert a new red node.
2. Fix any Red-Black property violations by walking up the tree, applying recoloring and rotations as needed. The three cases to handle (and their mirrors) are:
   - **Uncle is red**: Recolor the parent and uncle to black, grandparent to red, then continue fixing from the grandparent.
   - **Uncle is black, triangle case** (node is inner child): Rotate the parent to convert to the line case.
   - **Uncle is black, line case** (node is outer child): Rotate the grandparent and recolor.
3. After all fixes, ensure the root is black.

### Deletion

When deleting a key:

1. Find the node. If it has two children, replace it with its in-order successor (the smallest node in its right subtree), then delete the successor from its original position.
2. If the deleted node was black, fix the double-black violation using the four standard cases (and their mirrors):
   - **Case 1**: Sibling is red — rotate parent, recolor, and reduce to cases 2–4.
   - **Case 2**: Sibling is black with two black children — recolor sibling to red, move the double-black up to the parent.
   - **Case 3**: Sibling is black, near child is red, far child is black — rotate sibling to convert to case 4.
   - **Case 4**: Sibling is black, far child is red — rotate parent, recolor, done.
3. Ensure the root remains black after fixup.

### Search

Standard BST search — traverse left if the search key is less than the current node, right if greater. Return whether the key was found.

### In-Order Traversal

Recursive or iterative in-order walk: visit left subtree, then current node, then right subtree. Collect all keys in ascending order.

## Edge Cases

- Searching or deleting from an empty tree: `SEARCH` returns `FALSE`, `DELETE` is a no-op, `INORDER` outputs a blank line.
- Inserting a duplicate key: no-op, no output.
- Deleting a non-existent key: no-op.
- Inserting and then deleting all elements: tree returns to empty, `INORDER` outputs a blank line.
- Single-element tree: root must be black.

## Validation Mode

**Semantic**. The validator does not inspect tree structure or colors. It replays all operations against its own sorted data structure and checks that every `SEARCH` and `INORDER` output matches. Multiple valid tree shapes can produce the same observable output — any correct Red-Black Tree implementation will pass.

## Test Data

Test inputs and expected outputs are located at:

- Inputs: `tests/red_black_tree/inputs/`
- Expected outputs: `tests/red_black_tree/expected_outputs/`

There are 20 test cases covering: single inserts, ascending/descending sequences (forcing rotations), uncle-red recoloring, triangle and line rotation cases, deletion of red leaves, deletion of black nodes with various sibling configurations, root deletion, two-child deletion, full lifecycle (insert all then delete all), 100-element random stress, duplicate handling, empty-tree operations, and interleaved mixed operations.
