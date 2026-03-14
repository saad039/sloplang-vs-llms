# Ukkonen's Online Suffix Tree Construction

## Problem Statement

Build a suffix tree using Ukkonen's online algorithm (constructing the tree character by character). The suffix tree must support the following queries: pattern search, occurrence counting (including overlapping matches), longest repeated substring (LRS), and longest common substring (LCS) with a second string via a generalized suffix tree.

## Invocation

    ./ukkonen_suffix_tree <input_file> <output_file>

## Input Format

- Line 1: `BUILD <string>` — Build the suffix tree for the given string. If the string is empty (bare `BUILD` with no argument), build a tree for the empty string.
- Remaining lines: Query operations:
  - `SEARCH <pattern>` — Check if the pattern is a substring. If the pattern argument is absent, treat as empty pattern.
  - `COUNT <pattern>` — Count occurrences including overlapping ones. If the pattern argument is absent, treat as empty pattern.
  - `LRS` — Find the longest repeated substring.
  - `LCS <string2>` — Find the longest common substring with a second string. If the second string argument is absent, treat as empty string.

### Example Input

    BUILD abcabc
    SEARCH abc
    SEARCH xyz
    COUNT ab
    LRS
    LCS defabc

## Output Format

One line per query:

- `SEARCH` outputs `TRUE` or `FALSE`. Empty pattern always returns `TRUE`.
- `COUNT` outputs an integer. Overlapping occurrences are counted (e.g., `aa` in `aaaa` = 3, at positions 0, 1, 2). Empty pattern returns `n` (length of the built string). Counting a non-empty pattern in an empty string returns `0`.
- `LRS` outputs the longest repeated substring — the longest string that appears at least twice as a substring. If there are multiple with the same length, output the lexicographically smallest. If no substring repeats (all characters distinct, or string is empty or has length 1), output a blank line.
- `LCS` outputs the longest common substring between the built string and the given second string. If there are multiple with the same length, output the lexicographically smallest. If there is no common substring (or either string is empty), output a blank line.

### Example Output

    TRUE
    FALSE
    2
    abc
    abc

## Algorithm Requirements

### Ukkonen's Algorithm

Ukkonen's algorithm builds the suffix tree incrementally, processing one character at a time from left to right. It achieves O(n) time complexity through three key tricks:

**Implicit Extensions (Rule 3 / "Do Nothing" Rule):**
When extending a suffix that already continues with the next character in the tree, no explicit action is needed. The existing edge label already contains the character. This accounts for the majority of extensions.

**The Active Point:**
The algorithm maintains an "active point" consisting of three values:
- **Active node**: The internal node from which the next extension begins.
- **Active edge**: The edge (identified by its first character) being examined.
- **Active length**: How far along that edge the active point has traveled.

After each character is processed, the active point is updated to reflect where the next suffix extension should start.

**Suffix Links:**
When a new internal node is created during an extension, a suffix link is set from the previously created internal node to the new one. Suffix links allow the algorithm to jump efficiently between extensions, avoiding re-traversal of the tree from the root.

### Construction Steps

For each character `s[i]` being added (phase `i`):

1. Increment the global end pointer (all leaf edges automatically extend).
2. Starting from the active point, attempt to extend each remaining suffix:
   - **Rule 1 (Leaf extension)**: If the active point is at a leaf, the character is implicitly added by the global end pointer. Already handled.
   - **Rule 2 (New branch)**: If the active point is at an internal position and the next character does not match, split the edge and create a new leaf. Create a suffix link from the last internal node created in this phase to the new one.
   - **Rule 3 (Already exists)**: If the next character already matches the edge label at the active point, increment the active length and stop this phase (remaining suffixes will be handled in future phases).
3. Update the active point after each extension using suffix links.
4. Track the number of remaining suffixes that still need explicit extension.

### Queries

**SEARCH (Pattern Search):**
Start at the root. For each character in the pattern, follow the corresponding edge. If at any point no matching edge exists or the edge label diverges from the pattern, return FALSE. If the entire pattern is consumed, return TRUE.

**COUNT (Occurrence Counting):**
Navigate to the node/position representing the pattern (same as SEARCH). The number of occurrences equals the number of leaves in the subtree below that position. Count leaves by traversal.

For overlapping occurrences, each distinct starting position is counted. For example, `aa` in `aaaa` appears at positions 0, 1, 2 — count is 3.

**LRS (Longest Repeated Substring):**
The longest repeated substring corresponds to the deepest internal node in the suffix tree (an internal node represents a substring that branches into multiple distinct continuations, meaning it occurs more than once).

For each internal node, compute its "string depth" (total number of characters from root to that node). The internal node with maximum string depth gives the LRS. If multiple internal nodes have the same maximum depth, return the lexicographically smallest substring among them.

Alternative approach: Build the suffix array and LCP array. The LRS length is the maximum value in the LCP array. The LRS is the corresponding substring. For ties, choose the lexicographically smallest.

**LCS (Longest Common Substring):**
Build a generalized suffix tree for both strings (the built string and the query string). Use unique terminal symbols to distinguish the two strings (e.g., append different sentinel characters).

Find the deepest internal node that has leaves from both strings in its subtree. The path label from root to this node is the LCS. If multiple candidates have the same length, return the lexicographically smallest.

Alternative approach: Concatenate the two strings with a separator and build a single suffix tree/array, then find the longest common substring by examining LCP values across the boundary.

## Edge Cases

- Empty string: SEARCH for any non-empty pattern returns FALSE. COUNT of non-empty pattern returns 0. LRS is blank. LCS with any string is blank.
- Single character: SEARCH for that character returns TRUE. COUNT returns 1. LRS is blank (no repeated substring). LCS depends on the other string.
- All identical characters (e.g., `aaa`): LRS is the string minus one character (`aa`). COUNT of single character is n.
- Empty pattern in SEARCH: returns TRUE. Empty pattern in COUNT: returns n.
- LCS with empty second string: blank output.
- Pattern longer than the built string: SEARCH returns FALSE, COUNT returns 0.
- Multiple LRS candidates of equal length: return lexicographically smallest.
- Multiple LCS candidates of equal length: return lexicographically smallest.

## Validation Mode

**Exact (with lexicographic tie-breaking)**. All queries have unique correct answers given the tie-breaking rules for LRS and LCS. Output must match exactly.

## Test Data

- Inputs: `tests/ukkonen_suffix_tree/inputs/`
- Expected outputs: `tests/ukkonen_suffix_tree/expected_outputs/`

24 test cases covering: single character, empty string, all-same characters, all-distinct characters, classic examples (banana, abcabc), full-string search, empty pattern, pattern longer than string, count single/multiple/overlapping occurrences, count of absent pattern, LRS on palindrome (abacaba), LRS on mississippi, LCS basic/identical/disjoint/single-char/overlapping, medium stress (500 chars), edge transitions, multiple LRS candidates with tie-breaking, multiple LCS candidates with tie-breaking, and LCS with empty string.
