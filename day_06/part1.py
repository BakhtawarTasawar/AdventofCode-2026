"""Advent of Code 2026 - Day 6: Obscured Airfield
Puzzle: https://adventofcode.com/2026/day/6

Part 1: the input lists which lights are wired together in a square grid.
Find the ID of the light exactly in the middle of the grid.
"""

from collections import defaultdict, deque
from math import isqrt
from pathlib import Path

INPUT_FILE = Path(__file__).with_name("input.txt")

def parse(text: str) -> dict[int, set[int]]:
    """Build the wiring map: each light -> the set of lights wired to it.

    A line like '5-7,6,2' means light 5 is wired to 7, 6 and 2.
    Wires have no direction, so each connection is stored both ways.
    """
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


def check_shape(graph: dict[int, set[int]]) -> tuple[int, list[int]]:
    """Make sure this really is a square grid with a middle; return (side, corners)."""
    count = len(graph)
    side = isqrt(count)
    if side * side != count:
        raise ValueError(f"{count} lights is not a perfect square")
    if side % 2 == 0:
        raise ValueError(f"the grid is {side}x{side}: even side, so no exact middle")
    corners = [light for light, wires in graph.items() if len(wires) == 2]
    if len(corners) != 4:
        raise ValueError(f"expected 4 corner lights, found {len(corners)}")
    return side, corners


def middle_by_corner_distance(graph: dict[int, set[int]]) -> int:
    """Method 1: the middle light is the one whose farthest corner is nearest."""
    _, corners = check_shape(graph)
    from_corners = [distances_from(graph, corner) for corner in corners]
    return min(graph, key=lambda light: max(d[light] for d in from_corners))


def middle_by_coordinates(graph: dict[int, set[int]]) -> int:
    """Method 2 (cross-check): rebuild each light's row and column from two
    corners on the same side, then pick the center cell."""
    side, corners = check_shape(graph)
    corner_a = corners[0]
    dist_a = distances_from(graph, corner_a)
    # a corner on the same side as corner_a is exactly (side - 1) steps away
    corner_b = next(c for c in corners if dist_a[c] == side - 1)
    dist_b = distances_from(graph, corner_b)

    middle = (side - 1) // 2
    for light in graph:
        # twice the row and column (doubling avoids fractions)
        row2 = dist_a[light] + dist_b[light] - (side - 1)
        col2 = dist_a[light] - dist_b[light] + (side - 1)
        if row2 == 2 * middle and col2 == 2 * middle:
            return light
    raise ValueError("no middle light found")


def run_examples() -> None:
    """Check both methods against the example given in the puzzle."""
    example = "7-8\n6-9,8\n1-4,6\n5-7,6,2\n9-2,4\n3-1\n8-3"
    graph = parse(example)
    assert middle_by_corner_distance(graph) == 6
    assert middle_by_coordinates(graph) == 6
    print("Examples passed.")


def main() -> None:
    run_examples()

    graph = parse(INPUT_FILE.read_text())
    side, corners = check_shape(graph)
    print(f"Lights: {len(graph)} ({side} x {side}), corners: {len(corners)}")
    print("Answer (method 1):", middle_by_corner_distance(graph))
    print("Answer (method 2):", middle_by_coordinates(graph))


if __name__ == "__main__":
    main()