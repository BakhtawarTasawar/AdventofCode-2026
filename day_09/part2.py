"""Advent of Code 2026 - Day 9: Peaceful Parlor (Part 2)
Puzzle: https://adventofcode.com/2026/day/9

Part 2: repair every damaged trace so that all traces form ONE closed loop,
then add up the print time of the finished board.

Every tile that is not an obstruction has exactly two links to its neighbors,
so the finished board is a single loop through all of those tiles. The solver
fills in links by simple deduction and, when that is not enough, tries a
choice and backs out if it leads to a contradiction.
"""

from collections import deque
from pathlib import Path

# Works in Google Colab (file uploaded to /content) and when run as a script.
INPUT_FILE = Path(__file__).with_name("input.txt")

UP, DOWN, LEFT, RIGHT = (-1, 0), (1, 0), (0, -1), (0, 1)
DIRECTIONS = (UP, DOWN, LEFT, RIGHT)
OPPOSITE = {UP: DOWN, DOWN: UP, LEFT: RIGHT, RIGHT: LEFT}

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

UNKNOWN, CONNECTED, NOT_CONNECTED = 0, 1, 2     # state of a link between two tiles


class Contradiction(Exception):
    """The current choices cannot lead to a valid board."""


def parse(text: str) -> list[str]:
    """Read the board and check that it is a rectangle of valid tiles."""
    grid = [line.strip() for line in text.splitlines() if line.strip()]
    if len({len(row) for row in grid}) != 1:
        raise ValueError("the rows do not all have the same length")
    invalid = set("".join(grid)) - VALID_TILES
    if invalid:
        raise ValueError(f"invalid tiles in input: {sorted(invalid)}")
    return grid


class Board:
    """The tiles that can hold a trace, and the possible links between them."""

    def __init__(self, grid: list[str]) -> None:
        self.grid = grid
        self.height, self.width = len(grid), len(grid[0])
        self.cells = [(r, c) for r in range(self.height) for c in range(self.width)
                      if grid[r][c] != "#"]
        index = {cell: i for i, cell in enumerate(self.cells)}
        self.count = len(self.cells)

        self.links: list[tuple[int, int]] = []             # pairs of neighboring tiles
        link_of: dict[tuple[int, tuple[int, int]], int] = {}
        for (r, c) in self.cells:
            for d in (RIGHT, DOWN):
                other = (r + d[0], c + d[1])
                if other in index:
                    number = len(self.links)
                    self.links.append((index[(r, c)], index[other]))
                    link_of[(index[(r, c)], d)] = number
                    link_of[(index[other], OPPOSITE[d])] = number
        # for every tile: its link in each of the four directions (None = nothing there)
        self.tile_links = [[link_of.get((i, d)) for d in DIRECTIONS] for i in range(self.count)]


def starting_links(board: Board) -> list[int]:
    """Set the links that the already-known traces force."""
    links = [UNKNOWN] * len(board.links)
    for i, (r, c) in enumerate(board.cells):
        tile = board.grid[r][c]
        if tile not in SHAPES:
            continue
        for k, d in enumerate(DIRECTIONS):
            wanted = d in SHAPES[tile]
            number = board.tile_links[i][k]
            if number is None:
                if wanted:
                    raise Contradiction(f"trace at row {r + 1}, column {c + 1} points at nothing")
                continue
            value = CONNECTED if wanted else NOT_CONNECTED
            if links[number] not in (UNKNOWN, value):
                raise Contradiction(f"traces disagree near row {r + 1}, column {c + 1}")
            links[number] = value
    return links


def propagate(board: Board, links: list[int], seeds=None) -> None:
    """Fill in every link that is forced, until nothing more can be deduced.

    Rules: each tile has exactly two connected links; and a link may not close
    a loop unless that loop would contain every tile.
    """
    queue = deque(range(board.count) if seeds is None else seeds)
    queued = [False] * board.count
    for tile in queue:
        queued[tile] = True

    def decide(number: int, value: int) -> None:
        if links[number] == value:
            return
        if links[number] != UNKNOWN:
            raise Contradiction("a link was forced both ways")
        links[number] = value
        for tile in board.links[number]:
            if not queued[tile]:
                queued[tile] = True
                queue.append(tile)

    while True:
        # Rule 1: exactly two connected links per tile
        while queue:
            tile = queue.popleft()
            queued[tile] = False
            mine = [n for n in board.tile_links[tile] if n is not None]
            connected = sum(1 for n in mine if links[n] == CONNECTED)
            possible = sum(1 for n in mine if links[n] != NOT_CONNECTED)
            if connected > 2 or possible < 2:
                raise Contradiction("a tile cannot have exactly two links")
            if connected == 2:
                for n in mine:
                    if links[n] == UNKNOWN:
                        decide(n, NOT_CONNECTED)
            elif possible == 2:
                for n in mine:
                    if links[n] == UNKNOWN:
                        decide(n, CONNECTED)

        # Rule 2: no loop that leaves some tile out
        parent = list(range(board.count))
        size = [1] * board.count

        def find(x: int) -> int:
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        for number, (a, b) in enumerate(board.links):
            if links[number] == CONNECTED:
                ra, rb = find(a), find(b)
                if ra == rb:
                    if size[ra] != board.count:
                        raise Contradiction("a loop that leaves tiles out")
                else:
                    if size[ra] < size[rb]:
                        ra, rb = rb, ra
                    parent[rb] = ra
                    size[ra] += size[rb]
        changed = False
        for number, (a, b) in enumerate(board.links):
            if links[number] == UNKNOWN:
                ra, rb = find(a), find(b)
                if ra == rb and size[ra] != board.count:
                    decide(number, NOT_CONNECTED)
                    changed = True
        if not changed:
            return


def is_single_loop(board: Board, links: list[int]) -> bool:
    """True if every tile has two links and they form one loop through all tiles."""
    neighbors: list[list[int]] = [[] for _ in range(board.count)]
    for number, (a, b) in enumerate(board.links):
        if links[number] == CONNECTED:
            neighbors[a].append(b)
            neighbors[b].append(a)
    if any(len(n) != 2 for n in neighbors):
        return False
    seen = {0}
    stack = [0]
    while stack:
        for other in neighbors[stack.pop()]:
            if other not in seen:
                seen.add(other)
                stack.append(other)
    return len(seen) == board.count


def pick_link(board: Board, links: list[int], from_end: bool):
    """Choose an undecided link to try next (preferring one beside a trace end)."""
    best = fallback = None
    for number, state in enumerate(links):
        if state != UNKNOWN:
            continue
        if fallback is None or from_end:
            fallback = number
        for tile in board.links[number]:
            ones = sum(1 for n in board.tile_links[tile] if n is not None and links[n] == CONNECTED)
            if ones == 1 and (best is None or from_end):
                best = number
    return best if best is not None else fallback


def solve(board: Board, limit: int = 2, from_end: bool = False, max_steps: int = 100000):
    """Find up to `limit` ways to complete the board as one loop.

    `from_end` only changes the order in which choices are tried; a board with
    exactly one solution gives the same result either way.
    """
    solutions: list[list[int]] = []
    steps = 0

    def search(links: list[int], seeds) -> None:
        nonlocal steps
        steps += 1
        if steps > max_steps:
            raise RuntimeError("too many search steps")
        try:
            propagate(board, links, seeds)
        except Contradiction:
            return
        number = pick_link(board, links, from_end)
        if number is None:
            if is_single_loop(board, links):
                solutions.append(list(links))
            return
        for value in ((NOT_CONNECTED, CONNECTED) if from_end else (CONNECTED, NOT_CONNECTED)):
            attempt = list(links)
            attempt[number] = value
            search(attempt, list(board.links[number]))
            if len(solutions) >= limit:
                return

    try:
        search(starting_links(board), None)
    except Contradiction:
        pass
    return solutions


def to_rows(board: Board, links: list[int]) -> list[str]:
    """The finished board as text."""
    rows = [["#"] * board.width for _ in range(board.height)]
    for i, (r, c) in enumerate(board.cells):
        connected = frozenset(
            d for k, d in enumerate(DIRECTIONS)
            if board.tile_links[i][k] is not None and links[board.tile_links[i][k]] == CONNECTED)
        rows[r][c] = SHAPE_BY_CONNECTIONS[connected]
    return ["".join(row) for row in rows]


def verify(rows: list[str], original: list[str]) -> bool:
    """Independent check of a finished board, written without the solver's data:
    known tiles unchanged, every link mutual, and one loop through every trace."""
    height, width = len(rows), len(rows[0])
    traces = [(r, c) for r in range(height) for c in range(width) if rows[r][c] != "#"]
    for r in range(height):
        for c in range(width):
            if original[r][c] != "." and original[r][c] != rows[r][c]:
                return False
            if rows[r][c] == "#":
                continue
            for d in DIRECTIONS:
                nr, nc = r + d[0], c + d[1]
                here = d in SHAPES[rows[r][c]]
                there = (0 <= nr < height and 0 <= nc < width and rows[nr][nc] != "#"
                         and OPPOSITE[d] in SHAPES[rows[nr][nc]])
                if here != there:
                    return False
    # walk around the loop from one trace and count the tiles
    start = traces[0]
    previous, current, steps = None, start, 0
    while True:
        r, c = current
        options = [(r + d[0], c + d[1]) for d in SHAPES[rows[r][c]]]
        following = options[0] if previous is None or options[0] != previous else options[1]
        previous, current = current, following
        steps += 1
        if current == start:
            break
        if steps > len(traces):
            return False
    return steps == len(traces)


def print_time(rows: list[str]) -> int:
    """Base print time times the position factor (1 + row + 1000 * column)."""
    return sum(PRINT_TIME[tile] * (1 + r + 1000 * c)
               for r, row in enumerate(rows) for c, tile in enumerate(row) if tile in PRINT_TIME)


def run_examples() -> None:
    """Check against the examples given in the puzzle."""
    examples = [
        ("...#..\n......\nF...F.\nL..7..\n......\n...#..", 662985),
        ("F-7#F7\nL.....\nF..JF.\nL..7..\nF.....\nL-J#LJ", 662985),
        ("..........\n.|.F..|...\n..|....-..\n...L.F-..J\nL...#...-.\n"
         ".....-...|\n..7#L..|..\n|.........\n..||..-.-.\n..........", 2663193),
    ]
    for text, expected in examples:
        grid = parse(text)
        board = Board(grid)
        for from_end in (False, True):
            found = solve(board, limit=5, from_end=from_end)
            assert len(found) == 1
            rows = to_rows(board, found[0])
            assert verify(rows, grid)
            assert print_time(rows) == expected
    print("Examples passed.")


def main() -> None:
    run_examples()

    grid = parse(INPUT_FILE.read_text())
    board = Board(grid)
    damaged = sum(row.count(".") for row in grid)
    print(f"Board: {len(grid)} rows x {len(grid[0])} columns, "
          f"{board.count} traces, {damaged} damaged")

    for label, from_end in (("method 1", False), ("method 2", True)):
        try:
            found = solve(board, limit=2, from_end=from_end)
        except RuntimeError as problem:
            print(f"{label}: {problem}")
            continue
        if not found:
            print(f"{label}: no way to make a single loop (contradiction)")
            continue
        rows = [to_rows(board, links) for links in found]
        print(f"{label}: {len(found)} solution(s) found, valid: {all(verify(r, grid) for r in rows)}")
        if len(found) > 1:
            print("   WARNING: more than one solution; totals:", [print_time(r) for r in rows])
        else:
            print(f"Answer ({label}):", print_time(rows[0]))


if __name__ == "__main__":
    main()