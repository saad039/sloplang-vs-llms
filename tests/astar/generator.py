"""Generate A* Pathfinding test cases with expected outputs using networkx.

Uses networkx.astar_path for pathfinding. 8-directional movement,
diagonal cost sqrt(2), cardinal cost 1, no corner cutting.
"""

import os
import sys
import math
import random

import networkx as nx

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from common import ensure_dirs, write_test

SQRT2 = math.sqrt(2)
DIRS = [(-1, 0), (1, 0), (0, -1), (0, 1),  # cardinal
        (-1, -1), (-1, 1), (1, -1), (1, 1)]  # diagonal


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
                        if abs(dr) + abs(dc) == 2:  # diagonal
                            if grid[r + dr][c] == "#" or grid[r][c + dc] == "#":
                                continue
                            weight = SQRT2
                        else:
                            weight = 1.0
                        G.add_edge((r, c), (nr, nc), weight=weight)
    return G


def astar(grid, rows, cols, start, goal):
    """Find shortest path using networkx A*."""
    if start == goal:
        return 0.0, [start]

    sr, sc = start
    gr, gc = goal
    if grid[sr][sc] == "#" or grid[gr][gc] == "#":
        return None, None

    G = build_grid_graph(grid, rows, cols)

    def heuristic(u, v):
        return math.sqrt((u[0] - v[0]) ** 2 + (u[1] - v[1]) ** 2)

    try:
        path = nx.astar_path(G, start, goal, heuristic=heuristic, weight="weight")
        cost = sum(G[path[i]][path[i + 1]]["weight"] for i in range(len(path) - 1))
        return cost, path
    except nx.NetworkXNoPath:
        return None, None


def make_test(grid, start, goal):
    """Build input lines and compute expected output."""
    rows = len(grid)
    cols = len(grid[0])
    input_lines = [f"ROWS {rows}", f"COLS {cols}"]
    for row in grid:
        input_lines.append(" ".join(row))
    input_lines.append(f"START {start[0]} {start[1]}")
    input_lines.append(f"GOAL {goal[0]} {goal[1]}")

    cost, path = astar(grid, rows, cols, start, goal)
    if cost is None:
        output_lines = ["NO PATH"]
    else:
        output_lines = [f"{cost:.6f}"]
        for r, c in path:
            output_lines.append(f"{r} {c}")

    return input_lines, output_lines


def make_grid(rows, cols, fill="."):
    return [[fill] * cols for _ in range(rows)]


def generate(base_dir):
    ensure_dirs(base_dir)

    # 01: 1x1 grid
    write_test(base_dir, 1, *make_test([["."] ], (0, 0), (0, 0)))

    # 02: 2x2 open, corner to corner
    g = make_grid(2, 2)
    write_test(base_dir, 2, *make_test(g, (0, 0), (1, 1)))

    # 03: Straight horizontal
    g = make_grid(1, 10)
    write_test(base_dir, 3, *make_test(g, (0, 0), (0, 9)))

    # 04: Straight vertical
    g = make_grid(10, 1)
    write_test(base_dir, 4, *make_test(g, (0, 0), (9, 0)))

    # 05: Diagonal, no obstacles
    g = make_grid(5, 5)
    write_test(base_dir, 5, *make_test(g, (0, 0), (4, 4)))

    # 06: Start surrounded by walls
    g = make_grid(5, 5)
    for dr, dc in DIRS:
        g[2 + dr][2 + dc] = "#"
    write_test(base_dir, 6, *make_test(g, (2, 2), (0, 0)))

    # 07: Goal surrounded by walls
    g = make_grid(7, 7)
    for dr, dc in DIRS:
        nr, nc = 3 + dr, 3 + dc
        if 0 <= nr < 7 and 0 <= nc < 7:
            g[nr][nc] = "#"
    g[3][3] = "."  # goal itself is passable
    write_test(base_dir, 7, *make_test(g, (0, 0), (3, 3)))

    # 08: 10x10 with obstacles, start=goal
    g = make_grid(10, 10)
    g[3][3] = "#"
    g[5][5] = "#"
    write_test(base_dir, 8, *make_test(g, (5, 3), (5, 3)))

    # 09: Narrow corridor
    g = [["#"] * 7 for _ in range(5)]
    for c in range(7):
        g[2][c] = "."
    g[0][0] = "."
    g[4][6] = "."
    g[1][0] = "."
    g[3][6] = "."
    write_test(base_dir, 9, *make_test(g, (2, 0), (2, 6)))

    # 10: Spiral maze
    g = make_grid(11, 11)
    # Outer walls with gap
    for i in range(11):
        g[0][i] = "#"
        g[10][i] = "#"
        g[i][0] = "#"
        g[i][10] = "#"
    g[1][1] = "."
    g[0][1] = "."  # entry
    g[10][9] = "."  # exit
    # Inner spiral walls
    for i in range(2, 9):
        g[2][i] = "#"
    for i in range(2, 9):
        g[i][8] = "#"
    for i in range(3, 9):
        g[8][i] = "#"
    for i in range(3, 8):
        g[i][2] = "#"
    g[2][2] = "."
    g[8][8] = "."
    write_test(base_dir, 10, *make_test(g, (1, 1), (9, 9)))

    # 11: 20x20 open field
    g = make_grid(20, 20)
    write_test(base_dir, 11, *make_test(g, (0, 0), (19, 19)))

    # 12: Diagonal blocked by adjacent wall
    g = make_grid(3, 3)
    g[0][1] = "#"  # blocks diagonal (0,0)->(1,1) because (0,1) is wall
    write_test(base_dir, 12, *make_test(g, (0, 0), (1, 1)))

    # 13: Two walls forming diagonal gap — must go around
    g = make_grid(4, 4)
    g[1][1] = "#"
    g[0][1] = "#"  # blocks diagonal (0,0)->(1,1) and forces detour
    write_test(base_dir, 13, *make_test(g, (0, 0), (2, 2)))

    # 14: Multiple paths same cost
    g = make_grid(3, 5)
    write_test(base_dir, 14, *make_test(g, (0, 0), (0, 4)))

    # 15: Nearly fully blocked
    g = [["#"] * 20 for _ in range(20)]
    g[0][0] = "."
    for i in range(20):
        g[i][0] = "."
    for j in range(20):
        g[19][j] = "."
    g[19][19] = "."
    write_test(base_dir, 15, *make_test(g, (0, 0), (19, 19)))

    # 16: 1xN single row
    g = make_grid(1, 15)
    write_test(base_dir, 16, *make_test(g, (0, 0), (0, 14)))

    # 17: Nx1 single column
    g = make_grid(15, 1)
    write_test(base_dir, 17, *make_test(g, (0, 0), (14, 0)))

    # 18: Checkerboard
    g = make_grid(6, 6)
    for r in range(6):
        for c in range(6):
            if (r + c) % 2 == 1:
                g[r][c] = "#"
    write_test(base_dir, 18, *make_test(g, (0, 0), (4, 4)))

    # 19: Start and goal adjacent
    g = make_grid(3, 3)
    write_test(base_dir, 19, *make_test(g, (1, 1), (1, 2)))

    # 20: 50x50 with 30% blockage
    random.seed(42)
    g = make_grid(50, 50)
    for r in range(50):
        for c in range(50):
            if random.random() < 0.3 and (r, c) != (0, 0) and (r, c) != (49, 49):
                g[r][c] = "#"
    write_test(base_dir, 20, *make_test(g, (0, 0), (49, 49)))


if __name__ == "__main__":
    base = os.path.dirname(os.path.abspath(__file__))
    generate(base)
    print(f"Generated {len(os.listdir(os.path.join(base, 'inputs')))} A* test cases")
