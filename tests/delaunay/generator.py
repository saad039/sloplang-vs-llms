"""Generate Delaunay Triangulation test cases with expected outputs.

Uses scipy.spatial.Delaunay as reference.
"""

import os
import sys
import math
import random

import numpy as np
from scipy.spatial import Delaunay

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from common import ensure_dirs, write_test


def compute_delaunay(points):
    """Compute Delaunay triangulation. Returns sorted triangles."""
    if len(points) < 3:
        return []

    pts = np.array(points)

    # Check collinearity
    if len(points) == 3:
        # Cross product check
        p0, p1, p2 = pts
        cross = (p1[0] - p0[0]) * (p2[1] - p0[1]) - (p1[1] - p0[1]) * (p2[0] - p0[0])
        if abs(cross) < 1e-10:
            return []

    # Check if all points are collinear
    if len(points) >= 3:
        p0 = pts[0]
        all_collinear = True
        for i in range(2, len(pts)):
            cross = (pts[1][0] - p0[0]) * (pts[i][1] - p0[1]) - (pts[1][1] - p0[1]) * (pts[i][0] - p0[0])
            if abs(cross) > 1e-10:
                all_collinear = False
                break
        if all_collinear:
            return []

    try:
        tri = Delaunay(pts)
        triangles = []
        for simplex in tri.simplices:
            t = tuple(sorted(simplex))
            triangles.append(t)
        triangles.sort()
        return triangles
    except Exception:
        return []


def make_test(points):
    """Build input/output lines."""
    input_lines = [f"POINTS {len(points)}"]
    for x, y in points:
        input_lines.append(f"{x} {y}")

    triangles = compute_delaunay(points)
    if not triangles:
        output_lines = [""]
    else:
        output_lines = [f"{a} {b} {c}" for a, b, c in triangles]

    return input_lines, output_lines


def generate(base_dir):
    ensure_dirs(base_dir)

    # 01: 3 points (single triangle)
    write_test(base_dir, 1, *make_test([(0.0, 0.0), (1.0, 0.0), (0.5, 1.0)]))

    # 02: 2 points
    write_test(base_dir, 2, *make_test([(0.0, 0.0), (1.0, 1.0)]))

    # 03: 1 point
    write_test(base_dir, 3, *make_test([(0.0, 0.0)]))

    # 04: 0 points
    write_test(base_dir, 4, *make_test([]))

    # 05: Square
    write_test(base_dir, 5, *make_test([(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]))

    # 06: 4 co-circular (on unit circle)
    write_test(base_dir, 6, *make_test([
        (1.0, 0.0), (0.0, 1.0), (-1.0, 0.0), (0.0, -1.0)
    ]))

    # 07: 3 collinear
    write_test(base_dir, 7, *make_test([(0.0, 0.0), (1.0, 0.0), (2.0, 0.0)]))

    # 08: 3 collinear + 2 off-line
    write_test(base_dir, 8, *make_test([
        (0.0, 0.0), (1.0, 0.0), (2.0, 0.0), (0.5, 1.0), (1.5, -1.0)
    ]))

    # 09: All collinear (5 points)
    write_test(base_dir, 9, *make_test([(float(i), 0.0) for i in range(5)]))

    # 10: Regular hexagon (no center)
    hex_pts = [(math.cos(math.pi * i / 3), math.sin(math.pi * i / 3)) for i in range(6)]
    write_test(base_dir, 10, *make_test(hex_pts))

    # 11: 3x3 grid
    grid_pts = [(float(i), float(j)) for i in range(3) for j in range(3)]
    write_test(base_dir, 11, *make_test(grid_pts))

    # 12: Point inside triangle
    write_test(base_dir, 12, *make_test([
        (0.0, 0.0), (4.0, 0.0), (2.0, 4.0), (2.0, 1.0)
    ]))

    # 13: Very close points
    write_test(base_dir, 13, *make_test([
        (0.0, 0.0), (1e-10, 1e-10), (1.0, 0.0), (0.0, 1.0)
    ]))

    # 14: Large coordinates
    write_test(base_dir, 14, *make_test([
        (0.0, 0.0), (1e6, 0.0), (5e5, 1e6), (1e6, 1e6), (0.0, 1e6)
    ]))

    # 15: Very small spacing
    base_x = 0.0
    pts = [(base_x + i * 1e-8, (i % 2) * 1e-8) for i in range(5)]
    # Make sure not all collinear
    pts.append((2.5e-8, 5e-8))
    write_test(base_dir, 15, *make_test(pts))

    # 16: Random 50 points
    random.seed(42)
    pts = [(random.random(), random.random()) for _ in range(50)]
    write_test(base_dir, 16, *make_test(pts))

    # 17: Convex 10-gon
    pts = [(math.cos(2 * math.pi * i / 10), math.sin(2 * math.pi * i / 10)) for i in range(10)]
    write_test(base_dir, 17, *make_test(pts))

    # 18: Cluster with outlier
    random.seed(43)
    pts = [(random.gauss(0, 0.1), random.gauss(0, 0.1)) for _ in range(9)]
    pts.append((100.0, 100.0))
    write_test(base_dir, 18, *make_test(pts))

    # 19: Duplicate points (deduplicate before triangulating)
    pts = [(0.0, 0.0), (1.0, 0.0), (0.5, 1.0), (1.0, 0.0), (0.0, 0.0)]
    seen_coords = {}
    for i, p in enumerate(pts):
        if p not in seen_coords:
            seen_coords[p] = i
    unique_indices = sorted(seen_coords.values())  # [0, 1, 2]
    unique_pts = [pts[i] for i in unique_indices]
    tris = compute_delaunay(unique_pts)
    idx_map = {j: unique_indices[j] for j in range(len(unique_indices))}
    mapped_tris = [tuple(sorted(idx_map[v] for v in t)) for t in tris]
    mapped_tris.sort()
    inp_lines = [f"POINTS {len(pts)}"]
    for x, y in pts:
        inp_lines.append(f"{x} {y}")
    out_lines = [f"{a} {b} {c}" for a, b, c in mapped_tris] if mapped_tris else [""]
    write_test(base_dir, 19, inp_lines, out_lines)

    # 20: 100 random points
    random.seed(44)
    pts = [(random.uniform(-10, 10), random.uniform(-10, 10)) for _ in range(100)]
    write_test(base_dir, 20, *make_test(pts))


if __name__ == "__main__":
    base = os.path.dirname(os.path.abspath(__file__))
    generate(base)
    print(f"Generated {len(os.listdir(os.path.join(base, 'inputs')))} Delaunay test cases")
