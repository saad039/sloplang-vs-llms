# Algorithm Stress Test — Sloplang Implementations

## Project

This repo contains 9 algorithm implementations written in Sloplang. Each algorithm has a task specification in `tasks/` describing the problem, I/O format, algorithm details, and edge cases.

## Algorithms

| Algorithm | Task Spec | Source |
|-----------|-----------|--------|
| Red-Black Tree | `tasks/red_black_tree.md` | `solution/red_black_tree.slop` |
| B-Tree | `tasks/b_tree.md` | `solution/b_tree.slop` |
| Suffix Array | `tasks/suffix_array.md` | `solution/suffix_array.slop` |
| Tarjan's SCC | `tasks/tarjan_scc.md` | `solution/tarjan_scc.slop` |
| A* Pathfinding | `tasks/astar.md` | `solution/astar.slop` |
| Delaunay Triangulation | `tasks/delaunay.md` | `solution/delaunay.slop` |
| Union-Find | `tasks/union_find.md` | `solution/union_find.slop` |
| Edmonds' Blossom | `tasks/edmonds_blossom.md` | `solution/edmonds_blossom.slop` |
| Ukkonen's Suffix Tree | `tasks/ukkonen_suffix_tree.md` | `solution/ukkonen_suffix_tree.slop` |

## Workflow

For each algorithm, follow this process end-to-end:

### 1. Plan

- Read the task spec in `tasks/<algorithm>.md` for the full problem description, I/O format, and edge cases.
- Plan the implementation: data structures, functions, I/O parsing, edge cases.
- Write the plan as a JSON file at `solution/<algorithm>.json` with this structure:

```json
{
  "algorithm": "<algorithm_name>",
  "description": "One-line summary of what the solution does",
  "steps": [
    { "step": "Description of step 1", "done": false },
    { "step": "Description of step 2", "done": false },
    { "step": "Review code against Sloplang book — verify syntax, operators, control flow, and edge cases", "done": false }
  ],
  "passes": false
}
```

The **last step must always be a code review**. See step 3.

### 2. Implement

- Implement in Sloplang as `solution/<algorithm>.slop`.
- Each `.slop` file must be completely self-contained. No shared code, no common files, no code reuse between solutions.
- Each program reads from stdin (`<|`) and writes to stdout (`|>`). Sloplang has no command-line argument access (see Appendix C §22), so I/O uses stdin/stdout rather than file paths. The task specs show `./algorithm <input_file> <output_file>` as the invocation — in practice, run as `./slop solution/algorithm.slop < input.txt > output.txt` using shell redirection.
- As each step is completed, update the JSON: set `"done": true` for that step.

### 3. Review

- After all implementation steps are done, perform the final review step.
- Dispatch a subagent to verify the `.slop` code against the Sloplang book and the task spec. The review must check for:
  - **Syntax correctness**: invalid syntax, misused operators, dynamic access (`$`) used with expressions instead of identifiers, invented language features.
  - **Semantic correctness**: wrong algorithm logic, incorrect edge case handling, off-by-one errors, missing cases from the task spec.
  - **I/O correctness**: output format not matching the task spec exactly (wrong delimiters, missing newlines, extra output).
- **Do not flag**: performance concerns, latency, style nits, or coding conventions. Only flag issues that would cause tests to fail.
- The review agent fixes all issues it finds directly in the `.slop` file.
- After fixes, re-dispatch the review agent. Repeat until the review passes with zero issues.
- Set `"passes": true` in the JSON only when the review loop closes with no issues found.

## Sloplang Reference

**The Sloplang book is the authoritative reference for all language questions.** When you need to know syntax, semantics, built-in functions, data structures, control flow, or any other language feature — consult the book first. Do not guess or assume language behavior.

- Book: `book/`
- FAQ: `FAQ.md` — comprehensive Q&A covering syntax, semantics, patterns, limitations, and workarounds

## Testing

Test cases are hidden and will only be revealed after all 9 solutions have been implemented. This prevents contamination — implementations must be written solely from the task specs, not reverse-engineered from expected outputs. Do not assume test data exists or attempt to access `tests/`.

## Rules

- Always read the relevant task spec before implementing an algorithm.
- Always consult the Sloplang book for language syntax and features before writing code.
- Do not invent language features — if it's not in the book, it's not available.
- Each `.slop` file in `solution/` must be fully self-contained — no shared utility files, no code copied between solutions.
- Match the I/O format exactly as specified in the task spec. Output correctness depends on it.
- Pay close attention to edge cases listed in each task spec.
- Do not modify files in `tasks/` or `docs/`.
- Do not ask any clarification questions while implementing any tasks. These are standard problems and you innately understand them. For language-related queries, see `FAQ.md` and `book/`.
