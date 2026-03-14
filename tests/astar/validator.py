"""Validator for A* Pathfinding — semantic validation.

Uses networkx for optimal cost computation.
Validates path constraints (steps, walls, corner-cutting) directly.
"""

import os
import sys
import math

import networkx as nx

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from common import read_lines, float_eq, run_validator, parse_actual_dir

SQRT2 = math.sqrt(2)
DIRS = [(-1, 0), (1, 0), (0, -1), (0, 1),
        (-1, -1), (-1, 1), (1, -1), (1, 1)]


def parse_input(input_lines):
    """Parse grid input file."""
    rows = int(input_lines[0].split()[1])
    cols = int(input_lines[1].split()[1])
    grid = []
    for i in range(2, 2 + rows):
        grid.append(input_lines[i].split())
    start_parts = input_lines[2 + rows].split()
    goal_parts = input_lines[3 + rows].split()
    start = (int(start_parts[1]), int(start_parts[2]))
    goal = (int(goal_parts[1]), int(goal_parts[2]))
    return grid, rows, cols, start, goal


def build_grid_graph(grid, rows, cols):
    """Build a networkx weighted graph from the grid."""
    G = nx.Graph()
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == ".":
                G.add_node((r, c))
                for dr, dc in DIRS:
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == ".":
                        if abs(dr) + abs(dc) == 2:
                            if grid[r + dr][c] == "#" or grid[r][c + dc] == "#":
                                continue
                            weight = SQRT2
                        else:
                            weight = 1.0
                        G.add_edge((r, c), (nr, nc), weight=weight)
    return G


def compute_optimal_cost(grid, rows, cols, start, goal):
    """Compute optimal cost using networkx A*."""
    if start == goal:
        return 0.0

    sr, sc = start
    gr, gc = goal
    if grid[sr][sc] == "#" or grid[gr][gc] == "#":
        return None

    G = build_grid_graph(grid, rows, cols)

    def heuristic(u, v):
        return math.sqrt((u[0] - v[0]) ** 2 + (u[1] - v[1]) ** 2)

    try:
        return nx.astar_path_length(G, start, goal, heuristic=heuristic, weight="weight")
    except nx.NetworkXNoPath:
        return None


def validate(input_path, expected_path, actual_path):
    input_lines = read_lines(input_path)
    actual_lines = read_lines(actual_path)
    grid, rows, cols, start, goal = parse_input(input_lines)
    optimal = compute_optimal_cost(grid, rows, cols, start, goal)

    # Check NO PATH case
    if optimal is None:
        if actual_lines and actual_lines[0] == "NO PATH":
            return True, "PASS (no path)"
        return False, "Expected NO PATH"

    if actual_lines and actual_lines[0] == "NO PATH":
        return False, "Got NO PATH but path exists"

    # Parse actual cost
    try:
        actual_cost = float(actual_lines[0])
    except (ValueError, IndexError):
        return False, f"Cannot parse cost from '{actual_lines[0] if actual_lines else ''}'"

    # Check cost optimality
    if not float_eq(actual_cost, optimal):
        return False, f"Cost {actual_cost:.6f} != optimal {optimal:.6f}"

    # Parse and validate path
    path = []
    for line in actual_lines[1:]:
        parts = line.split()
        if len(parts) != 2:
            continue
        path.append((int(parts[0]), int(parts[1])))

    if not path:
        return False, "No path coordinates found"
    if path[0] != start:
        return False, f"Path starts at {path[0]}, expected {start}"
    if path[-1] != goal:
        return False, f"Path ends at {path[-1]}, expected {goal}"

    # Validate each step
    computed_cost = 0.0
    for i in range(len(path)):
        r, c = path[i]
        if r < 0 or r >= rows or c < 0 or c >= cols:
            return False, f"Step {i} out of bounds: ({r}, {c})"
        if grid[r][c] == "#":
            return False, f"Step {i} lands on wall: ({r}, {c})"
        if i > 0:
            pr, pc = path[i - 1]
            dr, dc = r - pr, c - pc
            if abs(dr) > 1 or abs(dc) > 1:
                return False, f"Step {i}: invalid move ({pr},{pc})->({r},{c})"
            if abs(dr) + abs(dc) == 0:
                return False, f"Step {i}: zero movement"
            if abs(dr) + abs(dc) == 2:  # diagonal
                if grid[pr + dr][pc] == "#" or grid[pr][pc + dc] == "#":
                    return False, f"Step {i}: corner cutting at ({pr},{pc})->({r},{c})"
                computed_cost += SQRT2
            else:
                computed_cost += 1.0

    if not float_eq(computed_cost, actual_cost):
        return False, f"Path cost {computed_cost:.6f} != declared cost {actual_cost:.6f}"

    return True, "PASS"


if __name__ == "__main__":
    algo_dir = os.path.dirname(os.path.abspath(__file__))
    actual_dir_name = parse_actual_dir()
    print("A* Pathfinding Validation:")
    passed = run_validator(algo_dir, validate, actual_dir_name=actual_dir_name)
    sys.exit(0 if passed else 1)
