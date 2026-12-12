"""Advent of Code 2026 - Day 9: Peaceful Parlor
Puzzle: https://adventofcode.com/2026/day/9

Part 1: deduce the shape of as many damaged traces as possible and add up the
print time of every trace whose shape is known.
"""

from collections import deque
from pathlib import Path

INPUT_FILE = Path(__file__).with_name("input.txt")

UP, DOWN, LEFT, RIGHT = (-1, 0), (1, 0), (0, -1), (0, 1)
DIRECTIONS = (UP, DOWN, LEFT, RIGHT)
OPPOSITE = {UP: DOWN, DOWN: UP, LEFT: RIGHT, RIGHT: LEFT}

# Which two neighbors each trace connects to.
SHAPES = {
    "|": {UP, DOWN},
    "-": {LEFT, RIGHT},
    "F": {DOWN, RIGHT},
    "7": {DOWN, LEFT},
    "L": {UP, RIGHT},
    "J": {UP, LEFT},
}
SHAPE_BY_CONNECTIONS = {frozenset(c): name for name, c in SHAPES.items()}
PRINT_TIME = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
VALID_TILES = set("#.") | set(SHAPES)

Position = tuple[int, int]


def parse(text: str) -> list[str]:
    """Read the board and check that it is a rectangle of valid tiles."""
    grid = [line.strip() for line in text.splitlines() if line.strip()]
    if len({len(row) for row in grid}) != 1:
        raise ValueError("the rows do not all have the same length")
    invalid = set("".join(grid)) - VALID_TILES
    if invalid:
        raise ValueError(f"invalid tiles in input: {sorted(invalid)}")
    return grid


def print_time(row: int, col: int, shape: str) -> int:
    """Base print time times the position factor (1 + row + 1000 * column)."""
    return PRINT_TIME[shape] * (1 + row + 1000 * col)


def deduce_by_candidates(grid: list[str]) -> dict[Position, str]:
    """Method 1: keep a list of possible shapes for every tile and remove any
    shape that cannot work with what the four neighbors still allow.

    A tile connects to a neighbor exactly when that neighbor connects back.
    Obstructions and the edge of the board connect to nothing.
    Returns the tiles whose shape is certain.
    """
    height, width = len(grid), len(grid[0])
    candidates: dict[Position, set] = {}
    for r in range(height):
        for c in range(width):
            tile = grid[r][c]
            if tile == "#":
                candidates[(r, c)] = {None}              # None = connects to nothing
            elif tile == ".":
                candidates[(r, c)] = set(SHAPES)
            else:
                candidates[(r, c)] = {tile}

    def connections(shape) -> set:
        return SHAPES[shape] if shape else set()

    queue = deque(candidates)
    queued = set(candidates)
    while queue:
        pos = queue.popleft()
        queued.discard(pos)
        if candidates[pos] == {None}:
            continue
        r, c = pos
        removed = False
        for shape in list(candidates[pos]):
            for d in DIRECTIONS:
                neighbor = candidates.get((r + d[0], c + d[1]), {None})
                wants_link = d in SHAPES[shape]
                if not any((OPPOSITE[d] in connections(n)) == wants_link for n in neighbor):
                    candidates[pos].discard(shape)
                    removed = True
                    break
        if not candidates[pos]:
            raise ValueError(f"contradiction at row {r + 1}, column {c + 1}")
        if removed:
            for d in DIRECTIONS:
                other = (r + d[0], c + d[1])
                if other in candidates and other not in queued:
                    queue.append(other)
                    queued.add(other)

    return {pos: next(iter(s)) for pos, s in candidates.items()
            if len(s) == 1 and next(iter(s)) is not None}


def deduce_by_links(grid: list[str]) -> dict[Position, str]:
    """Method 2 (cross-check): think about the links between tiles instead.

    Every tile that is not an obstruction has exactly two links out of four.
    Each link is 'connected', 'not connected' or unknown, and these rules fill it in:
      - two links connected      -> the other two are not connected
      - two links not connected  -> the other two must be connected
    Returns the tiles whose two links are known.
    """
    height, width = len(grid), len(grid[0])
    link: dict[tuple[int, int, str], bool] = {}     # (row, col, 'R' or 'D') -> connected?

    def key(r: int, c: int, d: tuple[int, int]):
        if d == RIGHT:
            return (r, c, "R")
        if d == DOWN:
            return (r, c, "D")
        if d == LEFT:
            return (r, c - 1, "R")
        return (r - 1, c, "D")

    def state(r: int, c: int, d: tuple[int, int]):
        nr, nc = r + d[0], c + d[1]
        if not (0 <= nr < height and 0 <= nc < width) or grid[nr][nc] == "#":
            return False                              # nothing to connect to
        return link.get(key(r, c, d))                 # True, False or None (unknown)

    queue: deque[Position] = deque()

    def set_link(r: int, c: int, d: tuple[int, int], value: bool) -> None:
        nr, nc = r + d[0], c + d[1]
        current = state(r, c, d)
        if current is not None and current != value:
            raise ValueError(f"contradiction near row {r + 1}, column {c + 1}")
        if current is None:
            link[key(r, c, d)] = value
            queue.append((r, c))
            queue.append((nr, nc))

    for r in range(height):
        for c in range(width):
            tile = grid[r][c]
            if tile in SHAPES:
                for d in DIRECTIONS:
                    set_link(r, c, d, d in SHAPES[tile])
            if tile != "#":
                queue.append((r, c))

    while queue:
        r, c = queue.popleft()
        if grid[r][c] == "#":
            continue
        states = [state(r, c, d) for d in DIRECTIONS]
        connected = states.count(True)
        possible = 4 - states.count(False)
        if connected > 2 or possible < 2:
            raise ValueError(f"contradiction at row {r + 1}, column {c + 1}")
        if connected == 2:
            for d, s in zip(DIRECTIONS, states):
                if s is None:
                    set_link(r, c, d, False)
        elif possible == 2:
            for d, s in zip(DIRECTIONS, states):
                if s is None:
                    set_link(r, c, d, True)

    known: dict[Position, str] = {}
    for r in range(height):
        for c in range(width):
            if grid[r][c] == "#":
                continue
            states = [state(r, c, d) for d in DIRECTIONS]
            if states.count(True) == 2 and None not in states:
                connected = frozenset(d for d, s in zip(DIRECTIONS, states) if s)
                known[(r, c)] = SHAPE_BY_CONNECTIONS[connected]
    return known


def total_time(known: dict[Position, str]) -> int:
    """Add up the print time of every trace whose shape is known."""
    return sum(print_time(r, c, shape) for (r, c), shape in known.items())


def run_examples() -> None:
    """Check both methods against the examples given in the puzzle."""
    examples = [
        ("...#..\n......\nF...F.\nL..7..\n......\n...#..", 290521),
        ("F-7\n|#|\nL-J", 50104),
        ("..........\n.|.F..|...\n..|....-..\n...L.F-..J\nL...#...-.\n"
         ".....-...|\n..7#L..|..\n|.........\n..||..-.-.\n..........", 1853455),
    ]
    for text, expected in examples:
        grid = parse(text)
        assert total_time(deduce_by_candidates(grid)) == expected
        assert total_time(deduce_by_links(grid)) == expected
    print("Examples passed.")


def main() -> None:
    run_examples()

    grid = parse(INPUT_FILE.read_text())
    tiles = sum(len(row) for row in grid)
    damaged = sum(row.count(".") for row in grid)
    print(f"Board: {len(grid)} rows x {len(grid[0])} columns, "
          f"{tiles} tiles, {damaged} damaged")

    known1 = deduce_by_candidates(grid)
    known2 = deduce_by_links(grid)
    solved = sum(1 for (r, c) in known1 if grid[r][c] == ".")
    print(f"Damaged tiles deduced: {solved} of {damaged}")
    print("Both methods found the same shapes:", known1 == known2)
    print("Answer (method 1):", total_time(known1))
    print("Answer (method 2):", total_time(known2))


if __name__ == "__main__":
    main()