# A* Pathfinding

## Problem Statement

Given a 2D grid with passable and blocked cells, find the shortest path from a start cell to a goal cell using the A* search algorithm. Movement is 8-directional (cardinal and diagonal). Cardinal moves cost 1.0, diagonal moves cost sqrt(2) (approximately 1.414214). The heuristic is Euclidean distance. Corner cutting is disallowed — a diagonal move is blocked if either of the two adjacent cardinal cells is a wall.

## Invocation

    ./astar <input_file> <output_file>

## Input Format

- Line 1: `ROWS <r>` — Number of rows in the grid.
- Line 2: `COLS <c>` — Number of columns in the grid.
- Next `r` lines: Grid cells, space-separated. Each cell is either `.` (passable) or `#` (blocked).
- Line after grid: `START <row> <col>` — Start position (0-indexed).
- Last line: `GOAL <row> <col>` — Goal position (0-indexed).

### Example Input

    ROWS 5
    COLS 5
    . . . # .
    . # . # .
    . # . . .
    . . # . .
    . . . . .
    START 0 0
    GOAL 4 4

## Output Format

If a path exists:

- Line 1: The total path cost as a float with exactly 6 decimal places. For zero cost (start equals goal), output `0.000000`.
- Remaining lines: The path as coordinates, one `row col` pair per line, from start to goal inclusive.

If no path exists:

- Single line: `NO PATH`

When start equals goal, output `0.000000` on line 1 followed by a single coordinate line with the start/goal position.

### Example Output

    1.414214
    0 0
    1 1

## Algorithm Requirements

### A* Search

A* is a best-first graph search algorithm that finds the shortest path using a priority queue ordered by `f(n) = g(n) + h(n)`:

- `g(n)` is the actual cost from start to node `n`.
- `h(n)` is the heuristic estimate from node `n` to the goal.

**Steps:**

1. Initialize the open set (priority queue) with the start node, `g(start) = 0`, `f(start) = h(start)`.
2. While the open set is not empty:
   - Remove the node `n` with the smallest `f` value.
   - If `n` is the goal, reconstruct and output the path.
   - For each valid neighbor of `n`:
     - Compute `tentative_g = g(n) + cost(n, neighbor)`.
     - If `tentative_g < g(neighbor)` (or neighbor not yet reached), update `g(neighbor)`, set `f(neighbor) = tentative_g + h(neighbor)`, record `n` as the parent of `neighbor`, and add/update `neighbor` in the open set.
3. If the open set empties without reaching the goal, output `NO PATH`.

### Movement Rules

Eight directions are allowed:

- **Cardinal** (cost 1.0): up (-1,0), down (+1,0), left (0,-1), right (0,+1)
- **Diagonal** (cost sqrt(2)): up-left (-1,-1), up-right (-1,+1), down-left (+1,-1), down-right (+1,+1)

### Corner-Cutting Rule

A diagonal move from `(r, c)` to `(r+dr, c+dc)` where both `dr` and `dc` are non-zero is only allowed if **both** adjacent cardinal cells are passable:

- The cell `(r+dr, c)` must be `.` (passable).
- The cell `(r, c+dc)` must be `.` (passable).

If either is blocked (`#`), the diagonal move is not permitted. This prevents "cutting through" the corner of two diagonally-adjacent walls.

### Heuristic

Use Euclidean distance: `h(n) = sqrt((n.row - goal.row)^2 + (n.col - goal.col)^2)`. This heuristic is admissible and consistent for 8-directional movement with the given costs, guaranteeing A* finds the optimal path.

### Path Reconstruction

After reaching the goal, trace back through parent pointers from goal to start, then reverse to get the path from start to goal.

## Edge Cases

- 1x1 grid with start = goal: cost is `0.000000`, path is just the single cell.
- Start or goal on a blocked cell: output `NO PATH`.
- Start completely surrounded by walls: output `NO PATH`.
- Goal completely surrounded by walls: output `NO PATH`.
- Single-row or single-column grids: only cardinal moves are possible in one direction.
- Checkerboard pattern of walls: diagonal moves are never available, only cardinal moves through passable cells (if reachable).
- Multiple optimal paths with equal cost: any one of them is acceptable (the validator checks cost optimality and path validity, not the specific path chosen).
- Large grids with sparse or dense obstacles.

## Validation Mode

**Semantic**. The validator checks:

1. The path cost equals the optimal cost (within epsilon 1e-6).
2. Every step is a valid 8-directional move (each coordinate changes by at most 1).
3. No step lands on a blocked cell.
4. No diagonal move cuts corners.
5. The path starts at START and ends at GOAL.
6. The declared cost matches the sum of step costs along the path.

Any optimal path is accepted — the validator does not require a specific one.

## Test Data

- Inputs: `tests/astar/inputs/`
- Expected outputs: `tests/astar/expected_outputs/`

20 test cases covering: 1x1 grid, 2x2 open grid, straight horizontal/vertical paths, pure diagonal path, start/goal surrounded by walls (no path), start=goal on larger grid, narrow corridor, spiral maze, large open field (20x20), diagonal blocked by wall (corner-cutting test), multiple equal-cost paths, nearly fully blocked grid, single row/column grids, checkerboard pattern, adjacent start/goal, and 50x50 grid with 30% random blockage.
