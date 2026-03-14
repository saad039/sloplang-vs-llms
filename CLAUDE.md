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

1. Read the task spec in `tasks/<algorithm>.md` for the full problem description, I/O format, and edge cases.
2. Implement in Sloplang as `solution/<algorithm>.slop`.
3. Each `.slop` file must be completely self-contained. No shared code, no common files, no code reuse between solutions.
4. Each program reads from stdin (`<|`) and writes to stdout (`|>`). Sloplang has no command-line argument access (see Appendix C §22), so I/O uses stdin/stdout rather than file paths. The task specs show `./algorithm <input_file> <output_file>` as the invocation — in practice, run as `./slop solution/algorithm.slop < input.txt > output.txt` using shell redirection.

## Sloplang Reference

**The Sloplang book is the authoritative reference for all language questions.** When you need to know syntax, semantics, built-in functions, data structures, control flow, or any other language feature — consult the book first. Do not guess or assume language behavior.

- Book: `book/`
- FAQ: `FAQ.md` — comprehensive Q&A covering syntax, semantics, patterns, limitations, and workarounds

## Rules

- Always read the relevant task spec before implementing an algorithm.
- Always consult the Sloplang book for language syntax and features before writing code.
- Do not invent language features — if it's not in the book, it's not available.
- Each `.slop` file in `solution/` must be fully self-contained — no shared utility files, no code copied between solutions.
- Match the I/O format exactly as specified in the task spec. Output correctness depends on it.
- Pay close attention to edge cases listed in each task spec.
- Do not modify files in `tasks/` or `docs/`.
