"""Advent of Code 2026 - Day 10: Icy Expanse, Part 2.
Exact broadcast planning using BFS and A* with pattern databases.
No third-party packages needed.
"""
from array import array
from collections import deque
from heapq import heappop, heappush
from itertools import combinations, product
from math import prod
from pathlib import Path

INPUT_FILE = Path(__file__).with_name("input.txt") 
VALID_TILES = set("#.@S")
DIRECTIONS = ((-1, 0), (1, 0), (0, -1), (0, 1))
COMMANDS = "UDLR"
PATTERN_BUDGET = 2_000_000  # maximum total number of pattern entries
MAX_PATTERN = 500_000


def parse(text: str) -> list[list[str]]:
    """Split the input into regions and validate each map."""
    regions, current = [], []
    for line in text.splitlines():
        if line.strip():
            current.append(line.strip())
        elif current:
            regions.append(current)
            current = []
    if current:
        regions.append(current)
    if not regions:
        raise ValueError("Empty input")
    for number, region in enumerate(regions, 1):
        if len({len(row) for row in region}) != 1:
            raise ValueError(f"region {number}: inconsistent row lengths")
        if set("".join(region)) - VALID_TILES:
            raise ValueError(f"region {number}: invalid tiles")
    return regions


def build_components(region):
    """Independent connected areas; each area has a finite state graph."""
    tiles = {(r, c) for r, row in enumerate(region)
             for c, ch in enumerate(row) if ch != "#"}
    robots = {(r, c) for r, row in enumerate(region)
              for c, ch in enumerate(row) if ch == "@"}
    shelters = {(r, c) for r, row in enumerate(region)
                for c, ch in enumerate(row) if ch == "S"}
    if not robots:
        raise ValueError("A region needs at least one robot")
    unseen = set(tiles)
    components = []
    while unseen:
        seed = min(unseen)
        unseen.remove(seed)
        cells = {seed}
        queue = deque([seed])
        while queue:
            r, c = queue.popleft()
            for dr, dc in DIRECTIONS:
                v = r + dr, c + dc
                if v in unseen:
                    unseen.remove(v)
                    cells.add(v)
                    queue.append(v)
        initial = tuple(sorted(cells & robots))
        if not initial:
            continue
        goals = cells & shelters
        if len(goals) < len(initial):
            raise ValueError("Not enough reachable shelters")
        # Every reachable local configuration is assigned an integer ID.
        states = [initial]
        index = {initial: 0}
        transitions, finish = [], []
        for state in states:
            if all(p in goals for p in state):
                finish.append(index[state])
            row = []
            for dr, dc in DIRECTIONS:
                if len(state) == 1:
                    r, c = state[0]
                    v = r + dr, c + dc
                    nxt = (v,) if v in cells else state
                else:
                    # Frontmost robots move first, so a robot can follow
                    # another that vacates its tile in the same broadcast.
                    occupied = set(state)
                    for p in sorted(state, key=lambda x: x[0]*dr+x[1]*dc,
                                    reverse=True):
                        v = p[0]+dr, p[1]+dc
                        if v in cells and v not in occupied:
                            occupied.remove(p)
                            occupied.add(v)
                    nxt = tuple(sorted(occupied))
                if nxt not in index:
                    index[nxt] = len(states)
                    states.append(nxt)
                row.append(index[nxt])
            transitions.append(tuple(row))
        if not finish:
            raise ValueError("No local shelter configuration is reachable")
        # Reverse transitions are necessary: blocked moves are not invertible.
        reverse = [[[] for _ in states] for _ in DIRECTIONS]
        for u, row in enumerate(transitions):
            for d, v in enumerate(row):
                reverse[d][v].append(u)
        components.append((transitions, reverse, finish))
    return components


def pattern_database(components, indices):
    """Exact shortest broadcast distances for a subset of components."""
    sizes = [len(components[i][0]) for i in indices]
    strides = [prod(sizes[j+1:]) for j in range(len(sizes))]
    reverses = [components[i][1] for i in indices]
    goals = [components[i][2] for i in indices]
    distance = array("i", [-1]) * prod(sizes)
    queue = deque()
    for goal in product(*goals):
        code = sum(x*s for x, s in zip(goal, strides))
        distance[code] = 0
        queue.append(code)
    while queue:
        code = queue.popleft()
        depth = distance[code] + 1
        values = [(code//s)%n for s, n in zip(strides, sizes)]
        for d in range(4):
            choices = [rev[d][v] for rev, v in zip(reverses, values)]
            for previous in product(*choices):
                p = sum(x*s for x, s in zip(previous, strides))
                if distance[p] == -1:
                    distance[p] = depth
                    queue.append(p)
    return tuple(indices), tuple(strides), distance


def make_patterns(components):
    """Use individual, pair and small larger patterns within a memory budget."""
    n = len(components)
    sizes = [len(c[0]) for c in components]
    singles = [pattern_database(components, (i,)) for i in range(n)]
    budget = PATTERN_BUDGET
    candidates = []
    # For a sufficiently small complete product, this gives an exact heuristic.
    if n > 1 and prod(sizes) <= MAX_PATTERN:
        return singles + [pattern_database(components, tuple(range(n)))]
    for k in (2, 3):
        for indices in combinations(range(n), k):
            size = prod(sizes[i] for i in indices)
            if size <= MAX_PATTERN:
                strength = max(singles[i][2][0] for i in indices)
                candidates.append((k, strength, size, indices))
    # Prioritize pairs, then triples; harder starts receive priority.
    candidates.sort(key=lambda x: (x[0], -x[1], x[2]))
    patterns = singles[:]
    for _, _, size, indices in candidates:
        if size <= budget:
            patterns.append(pattern_database(components, indices))
            budget -= size
    return patterns


def fewest_instructions(region, method="astar", verbose=False):
    """Return the exact minimum and a valid broadcast sequence."""
    components = build_components(region)
    transitions = [c[0] for c in components]
    goals = [set(c[2]) for c in components]
    start = (0,) * len(components)
    patterns = make_patterns(components) if method == "astar" else []

    def heuristic(state):
        bound = 0
        for indices, strides, distance in patterns:
            code = sum(state[i]*s for i, s in zip(indices, strides))
            value = distance[code]
            if value < 0:
                return -1  # even the relaxed subset cannot reach its goals
            bound = max(bound, value)
        return bound

    def is_goal(state):
        return all(v in goal for v, goal in zip(state, goals))

    def move(state, d):
        return tuple(t[v][d] for t, v in zip(transitions, state))

    h = heuristic(start)
    if h < 0:
        raise ValueError("No valid broadcast sequence")
    best = {start: 0}
    parent = {}
    heap = [(h, 0, start)]
    expanded = 0
    while heap:
        _, negative_g, state = heappop(heap)
        g = -negative_g
        if g != best[state]:
            continue
        if is_goal(state):
            sequence = []
            cursor = state
            while cursor != start:
                cursor, d = parent[cursor]
                sequence.append(COMMANDS[d])
            sequence = "".join(reversed(sequence))
            # Replay independently of parent links to verify the result.
            check = start
            for command in sequence:
                check = move(check, COMMANDS.index(command))
            assert is_goal(check) and len(sequence) == g
            return g, sequence
        expanded += 1
        if verbose and expanded % 100000 == 0:
            print(f"  Expanded {expanded:,} states; frontier {len(heap):,}", flush=True)
        for d in range(4):
            nxt = move(state, d)
            ng = g + 1
            if ng >= best.get(nxt, float("inf")):
                continue
            h = heuristic(nxt)
            if h < 0:
                continue
            best[nxt] = ng
            parent[nxt] = state, d
            heappush(heap, (ng+h, -ng, nxt))
    raise ValueError("No valid broadcast sequence")


EXAMPLE = """###################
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


def run_examples():
    regions = parse(EXAMPLE)
    for method in ("bfs", "astar"):
        costs = [fewest_instructions(r, method)[0] for r in regions]
        assert costs == [21, 16, 34], (method, costs)
        assert prod(costs) == 11424
        print(f"{method.upper()} examples passed: {costs}, product = {prod(costs)}")


def main():
    run_examples()
    print("Reading:", INPUT_FILE)
    regions = parse(INPUT_FILE.read_text())
    robots = sum(row.count("@") for region in regions for row in region)
    shelters = sum(row.count("S") for region in regions for row in region)
    print(f"Regions: {len(regions)}, robots: {robots}, shelters: {shelters}")
    costs = []
    for number, region in enumerate(regions, 1):
        print(f"Solving region {number}...", flush=True)
        cost, sequence = fewest_instructions(region, verbose=True)
        costs.append(cost)
        print(f"Region {number}: {cost} instructions")
        print("Broadcast:", sequence)
    print("Minimum instructions per region:", costs)
    print("Answer (Part 2):", prod(costs))


if __name__ == "__main__":
    main()