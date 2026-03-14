# Delaunay Triangulation

## Problem Statement

Given a set of 2D points with floating-point coordinates, compute the Delaunay triangulation — a set of triangles connecting the points such that no point lies strictly inside the circumcircle of any triangle. The Delaunay triangulation maximizes the minimum angle across all triangulations, avoiding thin slivers.

## Invocation

    ./delaunay <input_file> <output_file>

## Input Format

- Line 1: `POINTS <n>` — The number of points.
- Next `n` lines: `<x> <y>` — Floating-point coordinates of each point (0-indexed by line order).

### Example Input

    POINTS 5
    0.0 0.0
    1.0 0.0
    0.5 1.0
    0.0 1.0
    1.0 1.0

## Output Format

One triangle per line. Each triangle is represented by three point indices (0-indexed, referencing the input order), sorted in ascending order within the triangle. Triangles are sorted lexicographically (compare first index, then second, then third).

For degenerate cases (fewer than 3 points, or all points collinear), output a single blank line.

### Example Output

    0 1 2
    0 2 3
    1 2 4
    2 3 4

## Algorithm Requirements

### Delaunay Property

A triangulation satisfies the Delaunay property if and only if: for every triangle in the triangulation, the circumcircle (the unique circle passing through all three vertices) contains no other input point strictly in its interior. Points exactly on the circumcircle are acceptable (this can happen with co-circular points).

### Construction Algorithm

Any correct Delaunay triangulation algorithm may be used. Common approaches:

**Bowyer-Watson (Incremental Insertion):**
1. Start with a large "super-triangle" that contains all input points.
2. Insert points one at a time. For each new point:
   - Find all triangles whose circumcircle contains the new point.
   - Remove those triangles, creating a star-shaped polygonal hole.
   - Create new triangles by connecting the new point to each edge of the hole.
3. After all points are inserted, remove any triangles that share vertices with the super-triangle.

**Divide and Conquer:**
1. Sort points by x-coordinate.
2. Recursively triangulate the left and right halves.
3. Merge the two triangulations along the dividing line.

**Randomized Incremental:**
Similar to Bowyer-Watson but with random insertion order for expected O(n log n) performance.

### Circumcircle Test

The core operation is the in-circle test: given a triangle (a, b, c) and a point p, determine if p lies inside the circumcircle of (a, b, c). This can be computed using the determinant:

For points a, b, c (ordered counterclockwise) and test point p, compute:

    | (a.x - p.x)  (a.y - p.y)  (a.x - p.x)^2 + (a.y - p.y)^2 |
    | (b.x - p.x)  (b.y - p.y)  (b.x - p.x)^2 + (b.y - p.y)^2 |
    | (c.x - p.x)  (c.y - p.y)  (c.x - p.x)^2 + (c.y - p.y)^2 |

If the determinant is positive (for counterclockwise-oriented triangle), p is inside the circumcircle. The sign of the orientation determinant of (a, b, c) determines whether to negate.

### Duplicate Point Handling

If the input contains duplicate points (same x and y coordinates), deduplicate them before triangulating. Use the first-occurrence index for each unique coordinate pair. Output triangle indices in terms of the original input indices (the first-occurrence indices of the deduplicated points).

### Output Formatting

After computing the triangulation:
1. For each triangle, sort its three vertex indices in ascending order.
2. Sort the list of triangles lexicographically.
3. Output one triangle per line.

## Edge Cases

- 0, 1, or 2 points: degenerate — output blank line.
- 3 collinear points: degenerate — output blank line.
- All points collinear: degenerate — output blank line.
- 3 non-collinear points: exactly one triangle.
- 4 co-circular points (all on the same circle): either diagonal of the quadrilateral produces a valid Delaunay triangulation. Both are accepted.
- Duplicate points: deduplicate using first-occurrence indices.
- Very close points (near-duplicate, 1e-10 apart): numerical stability challenge.
- Very large coordinates (1e6 range): floating-point precision matters.
- Very small spacing (1e-8): another precision test.

## Validation Mode

**Semantic**. The validator checks:

1. All triangle indices are valid (in range 0 to n-1).
2. No duplicate triangles.
3. Each triangle's indices are sorted ascending.
4. The Delaunay property holds: no point lies strictly inside the circumcircle of any triangle (within epsilon 1e-6).
5. The triangulation covers the convex hull: every edge of the convex hull appears in the triangulation.

For co-circular points, multiple valid triangulations may exist — any one satisfying the Delaunay property is accepted.

## Test Data

- Inputs: `tests/delaunay/inputs/`
- Expected outputs: `tests/delaunay/expected_outputs/`

20 test cases covering: single triangle (3 points), degenerate cases (0/1/2 points, collinear points), square, co-circular points, 3x3 grid, point inside a triangle, very close points, large coordinates, very small spacing, random 50 points, convex 10-gon, cluster with outlier, duplicate points, and random 100 points.
