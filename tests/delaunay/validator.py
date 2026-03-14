"""Validator for Delaunay Triangulation — semantic validation.

Uses scipy.spatial.ConvexHull for hull checks and numpy for
circumcircle determinant computation.
"""

import os
import sys

import numpy as np
from scipy.spatial import ConvexHull

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from common import read_lines, run_validator, parse_actual_dir

EPS = 1e-6


def circumcircle_contains(p, a, b, c):
    """Check if point p is strictly inside circumcircle of triangle (a,b,c).

    Uses numpy.linalg.det for the incircle determinant test.
    """
    d = a - p
    e = b - p
    f = c - p

    mat = np.array([
        [d[0], d[1], d[0]**2 + d[1]**2],
        [e[0], e[1], e[0]**2 + e[1]**2],
        [f[0], f[1], f[0]**2 + f[1]**2]
    ])
    det = np.linalg.det(mat)

    orient = np.linalg.det(np.array([
        [a[0] - c[0], a[1] - c[1]],
        [b[0] - c[0], b[1] - c[1]]
    ]))
    if orient < 0:
        det = -det

    return det > EPS


def parse_points(input_lines):
    """Return (n, points) from input lines."""
    n = int(input_lines[0].split()[1])
    points = []
    for i in range(1, n + 1):
        x, y = input_lines[i].split()
        points.append(np.array([float(x), float(y)]))
    return n, points


def parse_triangles(actual_lines):
    """Return (triangles, error_msg). error_msg is None on success."""
    triangles = []
    for line in actual_lines:
        line = line.strip()
        if not line:
            continue
        parts = line.split()
        if len(parts) != 3:
            return None, f"Invalid triangle format: '{line}'"
        a, b, c = int(parts[0]), int(parts[1]), int(parts[2])
        triangles.append((a, b, c))
    return triangles, None


def all_collinear(points):
    """Return True if all points are collinear."""
    pts = np.array(points)
    p0, p1 = pts[0], pts[1]
    for i in range(2, len(pts)):
        cross = ((p1[0] - p0[0]) * (pts[i][1] - p0[1]) -
                 (p1[1] - p0[1]) * (pts[i][0] - p0[0]))
        if abs(cross) > EPS:
            return False
    return True


def check_indices(triangles, n):
    """Return error string if any index is out of range, else None."""
    for a, b, c in triangles:
        for idx in (a, b, c):
            if idx < 0 or idx >= n:
                return f"Invalid index {idx} in triangle ({a},{b},{c})"
    return None


def check_sorted_unique(triangles):
    """Return error string if any triangle is unsorted or duplicated, else None."""
    seen = set()
    for a, b, c in triangles:
        if not (a < b < c):
            return f"Triangle ({a},{b},{c}) not sorted ascending"
        if (a, b, c) in seen:
            return f"Duplicate triangle ({a},{b},{c})"
        seen.add((a, b, c))
    return None


def check_delaunay_property(triangles, points, n):
    """Return error string if the Delaunay circumcircle property is violated, else None."""
    for a, b, c in triangles:
        for j in range(n):
            if j in (a, b, c):
                continue
            if any(np.linalg.norm(points[j] - points[v]) < EPS for v in (a, b, c)):
                continue
            if circumcircle_contains(points[j], points[a], points[b], points[c]):
                return f"Point {j} inside circumcircle of triangle ({a},{b},{c})"
    return None


def build_tri_edges(triangles):
    """Return set of normalized (min, max) edges from triangles."""
    tri_edges = set()
    for a, b, c in triangles:
        tri_edges.add((min(a, b), max(a, b)))
        tri_edges.add((min(b, c), max(b, c)))
        tri_edges.add((min(a, c), max(a, c)))
    return tri_edges


def hull_boundary_indices(u, v, pts_array, n):
    """Return sorted list of point indices on the hull boundary segment u→v."""
    pu = pts_array[u]
    seg = pts_array[v] - pu
    seg_len = np.linalg.norm(seg)
    indices = [u]
    for k in range(n):
        if k == u or k == v:
            continue
        pk = pts_array[k]
        cross = (pk[0] - pu[0]) * seg[1] - (pk[1] - pu[1]) * seg[0]
        if abs(cross) > EPS * seg_len:
            continue
        t = np.dot(pk - pu, seg) / (seg_len * seg_len)
        if EPS < t < 1 - EPS:
            indices.append(k)
    indices.append(v)
    indices.sort(key=lambda k, pu=pu, seg=seg: np.dot(pts_array[k] - pu, seg))
    return indices


def check_hull_coverage(triangles, points, n):
    """Return error string if any hull boundary sub-edge is missing from the triangulation, else None."""
    pts_array = np.array(points)
    try:
        hull = ConvexHull(pts_array)
    except Exception:
        return None  # Degenerate hull (e.g., collinear points)

    tri_edges = build_tri_edges(triangles)
    for simplex in hull.simplices:
        u, v = int(simplex[0]), int(simplex[1])
        boundary = hull_boundary_indices(u, v, pts_array, n)
        for i in range(len(boundary) - 1):
            a, b = boundary[i], boundary[i + 1]
            e = (min(a, b), max(a, b))
            if e not in tri_edges:
                return f"Convex hull boundary edge {e} not in triangulation"
    return None


def validate(input_path, expected_path, actual_path):
    input_lines = read_lines(input_path)
    actual_lines = read_lines(actual_path)

    n, points = parse_points(input_lines)

    if n < 3:
        empty = not actual_lines or (len(actual_lines) == 1 and actual_lines[0].strip() == "")
        return (True, "PASS (degenerate)") if empty else (False, "Expected empty output for degenerate case")

    triangles, err = parse_triangles(actual_lines)
    if err:
        return False, err

    if not triangles:
        return (True, "PASS (collinear)") if all_collinear(points) else (False, "Empty triangulation for non-degenerate points")

    for check in (
        lambda: check_indices(triangles, n),
        lambda: check_sorted_unique(triangles),
        lambda: check_delaunay_property(triangles, points, n),
        lambda: check_hull_coverage(triangles, points, n),
    ):
        err = check()
        if err:
            return False, err

    return True, "PASS"


if __name__ == "__main__":
    algo_dir = os.path.dirname(os.path.abspath(__file__))
    actual_dir_name = parse_actual_dir()
    print("Delaunay Triangulation Validation:")
    passed = run_validator(algo_dir, validate, actual_dir_name=actual_dir_name)
    sys.exit(0 if passed else 1)
