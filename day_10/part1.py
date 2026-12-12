"""Advent of Code 2026 - Day 10: Icy Expanse
Puzzle: https://adventofcode.com/2026/day/10

Part 1: for each region, find the fewest instructions that put every robot on
its own shelter, then multiply the results of all regions together.

Each instruction moves one robot one step. The robots are interchangeable, so
a robot that would block another can simply swap roles with it. The fewest
instructions is therefore the cheapest way of pairing every robot with its own
shelter, where the cost of a pair is the length of the shortest walk between them.
"""

from collections import deque
from math import prod
from pathlib import Path

INPUT_FILE = Path(__file__).with_name("input.txt") 

UNREACHABLE = 10 ** 9
VALID_TILES = set("#.@S")

Position = tuple[int, int]


def parse(text: str) -> list[list[str]]:
    """Split the input into regions (separated by blank lines) and check them."""
    regions: list[list[str]] = []
    current: list[str] = []
    for line in text.splitlines():
        if line.strip():
            current.append(line.strip())
        elif current:
            regions.append(current)
            current = []
    if current:
        regions.append(current)

    for number, region in enumerate(regions, start=1):
        if len({len(row) for row in region}) != 1:
            raise ValueError(f"region {number}: the rows do not all have the same length")
        invalid = set("".join(region)) - VALID_TILES
        if invalid:
            raise ValueError(f"region {number}: invalid tiles {sorted(invalid)}")
    return regions


def walking_distances(region: list[str], start: Position) -> dict[Position, int]:
    """Fewest steps from `start` to every tile a robot can reach (not through crystals)."""
    height, width = len(region), len(region[0])
    distance = {start: 0}
    queue = deque([start])
    while queue:
        r, c = queue.popleft()
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nxt = (r + dr, c + dc)
            if (0 <= nxt[0] < height and 0 <= nxt[1] < width
                    and region[nxt[0]][nxt[1]] != "#" and nxt not in distance):
                distance[nxt] = distance[(r, c)] + 1
                queue.append(nxt)
    return distance


def cost_table(region: list[str]) -> list[list[int]]:
    """For every robot (row) and shelter (column): the length of the shortest walk."""
    robots = [(r, c) for r, row in enumerate(region) for c, tile in enumerate(row) if tile == "@"]
    shelters = [(r, c) for r, row in enumerate(region) for c, tile in enumerate(row) if tile == "S"]
    table = []
    for robot in robots:
        distance = walking_distances(region, robot)
        table.append([distance.get(shelter, UNREACHABLE) for shelter in shelters])
    return table


def cheapest_pairing_hungarian(cost: list[list[int]]) -> int:
    """Method 1: the Hungarian algorithm (needs at least as many shelters as robots)."""
    rows, cols = len(cost), len(cost[0])
    inf = float("inf")
    u, v = [0] * (rows + 1), [0] * (cols + 1)
    match, way = [0] * (cols + 1), [0] * (cols + 1)
    for i in range(1, rows + 1):
        match[0] = i
        j0 = 0
        best = [inf] * (cols + 1)
        used = [False] * (cols + 1)
        while True:
            used[j0] = True
            i0, delta, j1 = match[j0], inf, 0
            for j in range(1, cols + 1):
                if not used[j]:
                    value = cost[i0 - 1][j - 1] - u[i0] - v[j]
                    if value < best[j]:
                        best[j], way[j] = value, j0
                    if best[j] < delta:
                        delta, j1 = best[j], j
            for j in range(cols + 1):
                if used[j]:
                    u[match[j]] += delta
                    v[j] -= delta
                else:
                    best[j] -= delta
            j0 = j1
            if match[j0] == 0:
                break
        while j0:
            j1 = way[j0]
            match[j0] = match[j1]
            j0 = j1
    return sum(cost[match[j] - 1][j - 1] for j in range(1, cols + 1) if match[j])


def cheapest_pairing_flow(cost: list[list[int]]) -> int:
    """Method 2 (cross-check): send one unit of flow per robot through a network
    robots -> shelters, always along the cheapest remaining route."""
    rows, cols = len(cost), len(cost[0])
    source, sink = 0, rows + cols + 1
    graph: list[list[list[int]]] = [[] for _ in range(sink + 1)]    # edge = [to, capacity, cost, reverse index]

    def add_edge(a: int, b: int, price: int) -> None:
        graph[a].append([b, 1, price, len(graph[b])])
        graph[b].append([a, 0, -price, len(graph[a]) - 1])

    for i in range(rows):
        add_edge(source, 1 + i, 0)
        for j in range(cols):
            if cost[i][j] < UNREACHABLE:
                add_edge(1 + i, 1 + rows + j, cost[i][j])
    for j in range(cols):
        add_edge(1 + rows + j, sink, 0)

    total = 0
    for _ in range(rows):
        distance = [float("inf")] * (sink + 1)
        distance[source] = 0
        previous: list = [None] * (sink + 1)
        queue = deque([source])
        waiting = {source}
        while queue:                                    # shortest route (edges may be negative)
            node = queue.popleft()
            waiting.discard(node)
            for index, (to, capacity, price, _) in enumerate(graph[node]):
                if capacity > 0 and distance[node] + price < distance[to]:
                    distance[to] = distance[node] + price
                    previous[to] = (node, index)
                    if to not in waiting:
                        waiting.add(to)
                        queue.append(to)
        if distance[sink] == float("inf"):
            return UNREACHABLE
        node = sink
        while node != source:
            before, index = previous[node]
            edge = graph[before][index]
            edge[1] -= 1
            graph[node][edge[3]][1] += 1
            node = before
        total += distance[sink]
    return total


def fewest_instructions(region: list[str], method) -> int:
    """Fewest instructions for one region, or an error if it cannot be solved."""
    table = cost_table(region)
    if not table or not table[0]:
        raise ValueError("a region needs at least one robot and one shelter")
    if len(table) > len(table[0]):
        raise ValueError("a region has more robots than shelters")
    total = method(table)
    if total >= UNREACHABLE:
        raise ValueError("a robot cannot reach any free shelter")
    return total


def run_examples() -> None:
    """Check both methods against the example given in the puzzle."""
    example = """###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################

#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################

#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################"""
    regions = parse(example)
    for method in (cheapest_pairing_hungarian, cheapest_pairing_flow):
        costs = [fewest_instructions(region, method) for region in regions]
        assert costs == [28, 36, 48]
        assert prod(costs) == 48384
    print("Examples passed.")


def main() -> None:
    run_examples()

    regions = parse(INPUT_FILE.read_text())
    robots = sum(row.count("@") for region in regions for row in region)
    shelters = sum(row.count("S") for region in regions for row in region)
    print(f"Regions: {len(regions)}, robots: {robots}, shelters: {shelters}")

    answers = {}
    for label, method in (("method 1", cheapest_pairing_hungarian), ("method 2", cheapest_pairing_flow)):
        costs = []
        for number, region in enumerate(regions, start=1):
            try:
                costs.append(fewest_instructions(region, method))
            except ValueError as problem:
                raise SystemExit(f"region {number}: {problem}")
        answers[label] = (costs, prod(costs))
        print(f"{label}: cheapest region {min(costs)}, most expensive {max(costs)}, "
              f"total {sum(costs)}")
    print("Both methods agree on every region:", answers["method 1"][0] == answers["method 2"][0])
    print("Answer (method 1):", answers["method 1"][1])
    print("Answer (method 2):", answers["method 2"][1])


if __name__ == "__main__":
    main()