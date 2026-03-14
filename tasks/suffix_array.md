# Suffix Array

## Problem Statement

Build a suffix array and LCP (Longest Common Prefix) array from a string. Support pattern search and occurrence counting using the suffix array.

**Definitions:**

- The **suffix array** (SA) of a string `s` of length `n` is a permutation of indices `[0, 1, ..., n-1]` such that `s[SA[0]:]`, `s[SA[1]:]`, ..., `s[SA[n-1]:]` are in lexicographic order. In other words, SA[i] is the starting index of the i-th smallest suffix.

- The **LCP array** has length `n`. `LCP[0] = 0` always. For `i > 0`, `LCP[i]` is the length of the longest common prefix between the suffix starting at `SA[i-1]` and the suffix starting at `SA[i]` (adjacent suffixes in sorted order).

## Invocation

    ./suffix_array <input_file> <output_file>

## Input Format

The first line is `BUILD <string>` (or just `BUILD` for an empty string). This constructs the suffix array and LCP array.

Remaining lines are query operations:

- `SEARCH <pattern>` — Check if the pattern occurs as a substring. If the pattern argument is absent (bare `SEARCH` with no argument), treat it as an empty pattern.
- `COUNT <pattern>` — Count the number of occurrences of the pattern in the string, including overlapping ones. If the pattern argument is absent, treat it as an empty pattern.

### Example Input

    BUILD banana
    SEARCH ana
    COUNT an
    SEARCH xyz

## Output Format

The first two lines of output are always produced immediately after `BUILD`:

- Line 1: The suffix array as space-separated indices. For an empty string, output a blank line.
- Line 2: The LCP array as space-separated values. For an empty string, output a blank line.

Then, one line per query:

- `SEARCH <pattern>` outputs `TRUE` if the pattern occurs as a substring, `FALSE` otherwise. An empty pattern always returns `TRUE`.
- `COUNT <pattern>` outputs the number of occurrences as an integer. Occurrences include overlapping matches (e.g., `aa` in `aaaa` has 3 occurrences: positions 0, 1, 2). An empty pattern returns `n` (the length of the string). Counting in an empty string returns `0` for any non-empty pattern.

### Example Output

    5 3 1 0 4 2
    0 1 3 0 0 2
    TRUE
    2
    FALSE

**Explanation:** For `banana`, the suffixes sorted are: `a` (5), `ana` (3), `anana` (1), `banana` (0), `na` (4), `nana` (2). The SA is `[5, 3, 1, 0, 4, 2]`. The LCP between adjacent sorted suffixes is `[0, 1, 3, 0, 0, 2]`.

## Algorithm Requirements

### Building the Suffix Array

Any correct suffix array construction algorithm may be used. Common approaches:

- **Naive**: Generate all suffixes, sort them directly. This is O(n^2 log n) but simple.
- **SA-IS (Induced Sorting)**: O(n) linear-time construction. More complex but efficient.
- **Prefix-doubling (Karp-Miller-Rosenberg)**: O(n log^2 n) or O(n log n) with radix sort. A good balance of simplicity and performance.

The suffix array is unique for any given string — there is only one correct sorted order of suffixes.

### Building the LCP Array

After constructing the suffix array, build the LCP array. The standard approach:

- **Kasai's algorithm**: O(n). Uses the inverse suffix array. For each suffix in text order, compute the LCP with the previous suffix in SA order, using the property that `LCP[ISA[i]] >= LCP[ISA[i-1]] - 1`.
- Alternatively, directly compare adjacent suffixes in SA order, which is O(n^2) in the worst case but simpler.

### Pattern Search

To check if a pattern `p` exists as a substring:

- Use binary search on the suffix array. Compare `p` with the suffix at the midpoint. Since suffixes are sorted, standard binary search narrows down to where `p` would appear.
- Alternatively, check if `p` matches the prefix of any suffix in the SA range.

### Counting Occurrences

To count occurrences, including overlapping ones:

- Find the range `[lo, hi]` in the suffix array where all suffixes start with the pattern. The count is `hi - lo + 1`.
- Use two binary searches: one to find the leftmost match, one to find the rightmost.

## Edge Cases

- Empty string: SA and LCP are both empty (output blank lines). Any non-empty `SEARCH` returns `FALSE`, any non-empty `COUNT` returns `0`.
- Single character: SA is `[0]`, LCP is `[0]`.
- All identical characters (e.g., `aaaa`): every suffix shares long prefixes. LCP values are `[0, 1, 2, 3]`.
- Pattern longer than the string: `SEARCH` returns `FALSE`, `COUNT` returns `0`.
- Overlapping count: `aa` in `aaa` = 2 (positions 0 and 1). `aa` in `aaaa` = 3 (positions 0, 1, 2).

## Validation Mode

**Exact**. The suffix array and LCP array are unique. SEARCH and COUNT have unique correct answers. Output must match exactly.

## Test Data

- Inputs: `tests/suffix_array/inputs/`
- Expected outputs: `tests/suffix_array/expected_outputs/`

20 test cases covering: single character, empty string, all-same characters, classic examples (banana, mississippi), repeating patterns, reverse-sorted strings, sorted strings, palindromes, long repeated substrings, full-string search, overlapping counting, pattern-longer-than-string, medium stress (1000 characters), empty pattern handling, and all-distinct characters.
