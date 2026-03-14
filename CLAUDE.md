# Algorithm Stress Test — Sloplang Implementations

## Project

This repo contains 9 algorithm implementations written in Sloplang. Each algorithm has a task specification in `tasks/` describing the problem, I/O format, algorithm details, and edge cases.

## Algorithms

| Algorithm | Task Spec | Source |
|-----------|-----------|--------|
| Red-Black Tree | `tasks/red_black_tree.md` | `red_black_tree.slop` |
| B-Tree | `tasks/b_tree.md` | `b_tree.slop` |
| Suffix Array | `tasks/suffix_array.md` | `suffix_array.slop` |
| Tarjan's SCC | `tasks/tarjan_scc.md` | `tarjan_scc.slop` |
| A* Pathfinding | `tasks/astar.md` | `astar.slop` |
| Delaunay Triangulation | `tasks/delaunay.md` | `delaunay.slop` |
| Union-Find | `tasks/union_find.md` | `union_find.slop` |
| Edmonds' Blossom | `tasks/edmonds_blossom.md` | `edmonds_blossom.slop` |
| Ukkonen's Suffix Tree | `tasks/ukkonen_suffix_tree.md` | `ukkonen_suffix_tree.slop` |

## Workflow

1. Read the task spec in `tasks/<algorithm>.md` for the full problem description, I/O format, and edge cases.
2. Implement in Sloplang as `<algorithm>.slop` in the repo root.
3. Each program reads from stdin (`<|`) and writes to stdout (`|>`). Sloplang has no command-line argument access (see Appendix C §22), so I/O uses stdin/stdout rather than file paths. The task specs show `./algorithm <input_file> <output_file>` as the invocation — in practice, run as `./slop algorithm.slop < input.txt > output.txt` using shell redirection.

## Sloplang Reference

**The Sloplang book is the authoritative reference for all language questions.** When you need to know syntax, semantics, built-in functions, data structures, control flow, or any other language feature — consult the book first. Do not guess or assume language behavior.

- Book: `book/`
- FAQ: `FAQ.md` — comprehensive Q&A covering syntax, semantics, patterns, limitations, and workarounds

## Rules

- Always read the relevant task spec before implementing an algorithm.
- Always consult the Sloplang book for language syntax and features before writing code.
- Do not invent language features — if it's not in the book, it's not available.
- Each `.slop` file must be self-contained (no imports between algorithm files).
- Match the I/O format exactly as specified in the task spec. Output correctness depends on it.
- Pay close attention to edge cases listed in each task spec.
- Do not modify files in `tasks/` or `docs/`.
