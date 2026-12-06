"""Advent of Code 2026 - Day 6: Obscured Airfield (Part 2)
Puzzle: https://adventofcode.com/2026/day/6

Part 2: orient the grid using three lights with known coordinates, then find
the coordinates of the light with ID 2026.
"""

from collections import defaultdict, deque
from fractions import Fraction
from math import isqrt
from pathlib import Path

INPUT_FILE = Path(__file__).with_name("input.txt")

# Where the lighting system says lights 1, 2 and 3 must be placed.
ANCHORS = [(1, (47, 30)), (2, (29, 59)), (3, (56, 35))]
TARGET = 2026

Point = tuple[int, int]


def parse(text: str) -> dict[int, set[int]]:
    """Build the wiring map; each connection is stored both ways."""
    graph: dict[int, set[int]] = defaultdict(set)
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        left, right = line.split("-", 1)
        light = int(left)
        for part in right.split(","):
            other = int(part)
            graph[light].add(other)
            graph[other].add(light)
    return graph


def distances_from(graph: dict[int, set[int]], start: int) -> dict[int, int]:
    """Number of wire steps from `start` to every light (breadth-first search)."""
    dist = {start: 0}
    queue = deque([start])
    while queue:
        light = queue.popleft()
        for neighbor in graph[light]:
            if neighbor not in dist:
                dist[neighbor] = dist[light] + 1
                queue.append(neighbor)
    return dist


def grid_positions(graph: dict[int, set[int]]) -> dict[int, Point]:
    """Give every light a (row, column) in the grid.

    The orientation is arbitrary at this stage; the anchors fix it later.
    """
    count = len(graph)
    side = isqrt(count)
    if side * side != count:
        raise ValueError(f"{count} lights is not a perfect square")
    corners = [light for light, wires in graph.items() if len(wires) == 2]
    if len(corners) != 4:
        raise ValueError(f"expected 4 corner lights, found {len(corners)}")

    corner_a = corners[0]
    dist_a = distances_from(graph, corner_a)
    # a corner on the same side as corner_a is exactly (side - 1) steps away
    corner_b = next(c for c in corners if dist_a[c] == side - 1)
    dist_b = distances_from(graph, corner_b)

    positions: dict[int, Point] = {}
    for light in graph:
        row2 = dist_a[light] + dist_b[light] - (side - 1)   # twice the row
        col2 = dist_a[light] - dist_b[light] + (side - 1)   # twice the column
        positions[light] = (row2 // 2, col2 // 2)
    return positions


def place_with_matrix(positions: dict[int, Point],
                      anchors: list[tuple[int, Point]], target: int) -> Point:
    """Method 1: solve for the 2x2 transformation matrix with exact fractions."""
    (id1, w1), (id2, w2), (id3, w3) = anchors
    g1, g2, g3 = positions[id1], positions[id2], positions[id3]

    grid = [[g2[0] - g1[0], g3[0] - g1[0]], [g2[1] - g1[1], g3[1] - g1[1]]]
    det = grid[0][0] * grid[1][1] - grid[0][1] * grid[1][0]
    if det == 0:
        raise ValueError("the three anchor lights are in a straight line")
    inverse = [[Fraction(grid[1][1], det), Fraction(-grid[0][1], det)],
               [Fraction(-grid[1][0], det), Fraction(grid[0][0], det)]]
    world = [[w2[0] - w1[0], w3[0] - w1[0]], [w2[1] - w1[1], w3[1] - w1[1]]]
    m = [[sum(world[i][k] * inverse[k][j] for k in range(2)) for j in range(2)]
         for i in range(2)]

    # Sanity check: the two grid directions must be perpendicular and equally long.
    dot = m[0][0] * m[0][1] + m[1][0] * m[1][1]
    if dot != 0 or m[0][0] ** 2 + m[1][0] ** 2 != m[0][1] ** 2 + m[1][1] ** 2:
        raise ValueError("anchors do not describe a square grid placement")

    gt = positions[target]
    d_row, d_col = gt[0] - g1[0], gt[1] - g1[1]
    x = w1[0] + m[0][0] * d_row + m[0][1] * d_col
    y = w1[1] + m[1][0] * d_row + m[1][1] * d_col
    if x.denominator != 1 or y.denominator != 1:
        raise ValueError(f"coordinates are not whole numbers: {x}, {y}")
    return int(x), int(y)


# --- tiny helpers for exact complex arithmetic (pairs of numbers) -------------
def c_mul(p, q):
    return (p[0] * q[0] - p[1] * q[1], p[0] * q[1] + p[1] * q[0])


def c_conj(p):
    return (p[0], -p[1])


def c_sub(p, q):
    return (p[0] - q[0], p[1] - q[1])


def c_div(p, q):
    norm = q[0] ** 2 + q[1] ** 2
    t = c_mul(p, c_conj(q))
    return (Fraction(t[0], norm), Fraction(t[1], norm))


def place_with_complex(positions: dict[int, Point],
                       anchors: list[tuple[int, Point]], target: int) -> Point:
    """Method 2 (cross-check): rotation + scaling is multiplication by one
    complex number. Try it with and without a mirror flip."""
    (id1, z1), (id2, z2), (id3, z3) = anchors
    g1, g2, g3, gt = (positions[i] for i in (id1, id2, id3, target))

    answers = []
    for mirrored in (False, True):
        def local(g):
            offset = c_sub(g, g1)
            return c_conj(offset) if mirrored else offset

        factor = c_div(c_sub(z2, z1), local(g2))
        if c_mul(factor, local(g3)) == c_sub(z3, z1):      # matches the third anchor too
            t = c_mul(factor, local(gt))
            answers.append((int(z1[0] + t[0]), int(z1[1] + t[1])))
    if len(answers) != 1:
        raise ValueError(f"expected exactly one valid orientation, got {answers}")
    return answers[0]


def run_examples() -> None:
    """Check both methods against the example given in the puzzle."""
    example = "7-8\n6-9,8\n1-4,6\n5-7,6,2\n9-2,4\n3-1\n8-3"
    positions = grid_positions(parse(example))
    anchors = [(1, (11, 20)), (2, (10, 22)), (3, (12, 20))]
    assert place_with_matrix(positions, anchors, 7) == (12, 22)
    assert place_with_complex(positions, anchors, 7) == (12, 22)
    print("Examples passed.")


def main() -> None:
    run_examples()

    graph = parse(INPUT_FILE.read_text())
    for light in [i for i, _ in ANCHORS] + [TARGET]:
        if light not in graph:
            raise SystemExit(f"error: light {light} is not in the input")

    positions = grid_positions(graph)
    side = isqrt(len(graph))
    print(f"Lights: {len(graph)} ({side} x {side})")
    print("Grid cells of 1, 2, 3 and target:",
          [positions[i] for i, _ in ANCHORS], positions[TARGET])

    x1, y1 = place_with_matrix(positions, ANCHORS, TARGET)
    x2, y2 = place_with_complex(positions, ANCHORS, TARGET)
    print(f"Answer (method 1): {x1},{y1}")
    print(f"Answer (method 2): {x2},{y2}")


if __name__ == "__main__":
    main()