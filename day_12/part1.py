from pathlib import Path
from heapq import heappush, heappop
import re

# Advent of Code 2026
# Day 12: Unfathomable Workshop - Part 1

INPUT_FILE = Path(__file__).with_name("input.txt") 
EXPANSIONS = 8
INF = float("inf")


def parse(text):
    """Parse recursive and mundane room diagrams."""

    recursive = {}
    mundane = {}
    room = None
    rows = []

    def save():
        if room is None:
            return

        k = len(rows[0])
        template = rows[:k]
        floor = rows[k:]

        if (
            len(template) != k
            or any(len(r) != k for r in template)
            or not floor
            or any(len(r) != len(floor) for r in floor)
            or set("".join(floor)) - set("#.")
        ):
            raise ValueError(f"Invalid diagrams for room {room}")

        recursive[room] = template
        mundane[room] = floor

    for line in text.splitlines():

        line = line.strip()

        if not line:
            continue

        match = re.fullmatch(r'Room\s+"(.)"\s*:', line)

        if match:
            save()
            room = match.group(1)
            rows = []
        else:
            if room is None:
                raise ValueError(f"Unexpected line: {line}")

            rows.append(line)

    save()

    if "T" not in recursive:
        raise ValueError("Room T missing")

    if len({len(g) for g in recursive.values()}) != 1:
        raise ValueError("Inconsistent recursive room sizes")

    if len({len(g) for g in mundane.values()}) != 1:
        raise ValueError("Inconsistent mundane room sizes")

    if any(
        ch not in recursive
        for grid in recursive.values()
        for row in grid
        for ch in row
    ):
        raise ValueError("Unknown room type")

    return recursive, mundane


def summarize(graph, size):
    """
    Compress a room into exact shortest distances between
    its useful boundary positions.
    """

    boundary = {
        p for p in graph
        if 0 in p or size - 1 in p
    }

    seen = set()
    result = {}

    for start in boundary:

        if start in seen:
            continue

        # Find the connected component
        component = [start]
        seen.add(start)

        for u in component:
            for v, _ in graph[u]:
                if v not in seen:
                    seen.add(v)
                    component.append(v)

        ports = set(component) & boundary

        # Remove dead-end boundary positions
        if len(ports) == 1:
            r, c = start

            # Keep corners because they can connect
            # to two neighboring rooms.
            if not (
                r in (0, size - 1)
                and c in (0, size - 1)
            ):
                continue

        # Dijkstra from every useful doorway
        for source in ports:

            result[source] = []
            remaining = ports - {source}

            best = {source: 0}
            heap = [(0, source)]

            while heap and remaining:

                dist, u = heappop(heap)

                if dist != best[u]:
                    continue

                if u in remaining:
                    result[source].append((u, dist))
                    remaining.remove(u)

                for v, weight in graph[u]:

                    nd = dist + weight

                    if nd < best.get(v, INF):
                        best[v] = nd
                        heappush(heap, (nd, v))

    return result


def mundane_summary(grid):
    """Calculate doorway distances for a mundane room."""

    n = len(grid)

    graph = {
        (r, c): []
        for r in range(n)
        for c in range(n)
        if grid[r][c] == "."
    }

    for r, c in graph:

        neighbors = (
            (r - 1, c),
            (r + 1, c),
            (r, c - 1),
            (r, c + 1)
        )

        for p in neighbors:
            if p in graph:
                graph[r, c].append((p, 1))

    return summarize(graph, n)


def expand_summary(template, summaries, size):
    """
    Combine smaller room summaries to represent a larger
    recursively expanded room without constructing its map.
    """

    graph = {}

    # Place each child room in its correct position
    for i, row in enumerate(template):

        for j, name in enumerate(row):

            dr = i * size
            dc = j * size

            for (r, c), edges in summaries[name].items():

                graph[r + dr, c + dc] = [
                    ((rr + dr, cc + dc), weight)
                    for (rr, cc), weight in edges
                ]

    # Connect adjacent rooms through their doorways
    for r, c in graph:

        # Vertical connections between rooms
        if (
            r % size == size - 1
            and (r + 1, c) in graph
        ):
            graph[r, c].append(((r + 1, c), 1))
            graph[r + 1, c].append(((r, c), 1))

        # Horizontal connections between rooms
        if (
            c % size == size - 1
            and (r, c + 1) in graph
        ):
            graph[r, c].append(((r, c + 1), 1))
            graph[r, c + 1].append(((r, c), 1))

    new_size = len(template) * size

    return summarize(graph, new_size)


def solve(text, expansions=EXPANSIONS, verbose=False):
    """Calculate the exact minimum left-to-right distance."""

    recursive, mundane = parse(text)

    size = len(mundane["T"])
    k = len(recursive["T"])

    # Base case: ordinary mundane room diagrams
    summaries = {
        name: mundane_summary(grid)
        for name, grid in mundane.items()
    }

    # Initial recursive deployment of T,
    # followed by eight additional recursive expansions.
    for level in range(expansions + 1):

        summaries = {
            name: expand_summary(
                template,
                summaries,
                size
            )
            for name, template in recursive.items()
        }

        size *= k

        if verbose:

            print(
                f"Level {level + 1}: "
                f"{size:,} x {size:,}",
                flush=True
            )

    # Find the cheapest path between any left boundary
    # position and any right boundary position.
    answer = min(
        (
            dist
            for (r, c), edges in summaries["T"].items()
            if c == 0
            for (rr, cc), dist in edges
            if cc == size - 1
        ),
        default=None
    )

    if size == 1 and summaries["T"]:
        return 0

    if answer is None:
        raise ValueError("No path from left to right")

    return answer


def run_examples():
    """Verify the algorithm against the puzzle examples."""

    example = """Room "T":

92tt9
2929t
TTt2T
ttt29
99t9t

##.##
##..#
..#..
#...#
##.##

Room "t":

t9tt9
9t2tt
t9t9t
tt22t
9tt29

##.##
##..#
..#..
#..##
##.##

Room "9":

92229
ttt9t
t2ttt
t9t29
9tt9t

##.##
###.#
..#..
#.###
##.##

Room "2":

92299
222t2
222t2
9t222
29229

##.##
#..##
..#..
##..#
##.##"""

    example_small = solve(example, expansions=0)
    example_large = solve(example, expansions=8)

    assert example_small == 40, (
        f"Small example failed: {example_small}"
    )

    assert example_large == 19472200, (
        f"Large example failed: {example_large}"
    )

    print("All example tests passed.")
    print("Example with 0 expansions:", example_small)
    print("Example with 8 expansions:", example_large)


def main():

    run_examples()

    print("\nReading:", INPUT_FILE)

    text = INPUT_FILE.read_text()

    recursive, mundane = parse(text)

    print("Room types:", len(recursive))
    print("Recursive expansions:", EXPANSIONS)

    print("\nCalculating shortest path...")

    answer = solve(
        text,
        expansions=EXPANSIONS,
        verbose=True
    )

    print("\n" + "=" * 55)
    print("Advent of Code 2026 - Day 12 - Part 1")
    print("Answer:", answer)
    print("=" * 55)


if __name__ == "__main__":
    main()