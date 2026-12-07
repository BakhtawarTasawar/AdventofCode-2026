"""Advent of Code 2026 - Day 7: Lava Flows
Puzzle: https://adventofcode.com/2026/day/7

Part 1: use the location instructions to find the coordinates of SHOVEL.
Each instruction is a true fact about positions, so it can be used in either
direction. Several instructions may describe the same location.
"""

import re
from collections import defaultdict, deque
from fractions import Fraction
from pathlib import Path

INPUT_FILE = Path(__file__).with_name("input.txt")
TARGET = "SHOVEL"

AT = re.compile(r"^([A-Z]+) is at ([+-]?\d+),([+-]?\d+)$")
OFFSET = re.compile(r"^([A-Z]+) is ([+-]\d+),([+-]\d+) from ([A-Z]+)$")
BETWEEN = re.compile(r"^([A-Z]+) is between ([A-Z]+) and ([A-Z]+)$")

Point = tuple[Fraction, Fraction]
Rule = tuple


def parse(text: str) -> list[Rule]:
    """Turn each instruction line into a small tuple."""
    rules: list[Rule] = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if match := AT.match(line):
            rules.append(("at", match[1], (int(match[2]), int(match[3]))))
        elif match := OFFSET.match(line):
            rules.append(("offset", match[1], match[4], (int(match[2]), int(match[3]))))
        elif match := BETWEEN.match(line):
            rules.append(("between", match[1], match[2], match[3]))
        else:
            raise ValueError(f"cannot read line: {line!r}")
    return rules


def names_in(rule: Rule) -> tuple[str, ...]:
    """The location names an instruction talks about."""
    if rule[0] == "at":
        return rule[1:2]
    if rule[0] == "offset":
        return rule[1:3]
    return rule[1:4]


def facts_from(rule: Rule, known: dict[str, Point]) -> list[tuple[str, Point]]:
    """Every position we can work out from this instruction, forwards or backwards."""
    facts: list[tuple[str, Point]] = []
    if rule[0] == "at":
        facts.append((rule[1], (Fraction(rule[2][0]), Fraction(rule[2][1]))))
    elif rule[0] == "offset":
        _, y, x, (dx, dy) = rule                    # y = x + (dx, dy)
        if x in known:
            facts.append((y, (known[x][0] + dx, known[x][1] + dy)))
        if y in known:
            facts.append((x, (known[y][0] - dx, known[y][1] - dy)))
    else:
        _, z, x, y = rule                           # z = halfway between x and y
        if x in known and y in known:
            facts.append((z, ((known[x][0] + known[y][0]) / 2,
                              (known[x][1] + known[y][1]) / 2)))
        if z in known and x in known:
            facts.append((y, (2 * known[z][0] - known[x][0],
                              2 * known[z][1] - known[x][1])))
        if z in known and y in known:
            facts.append((x, (2 * known[z][0] - known[y][0],
                              2 * known[z][1] - known[y][1])))
    return facts


def solve_worklist(rules: list[Rule]) -> tuple[dict[str, Point], list]:
    """Method 1: re-check only the instructions that mention a newly known location."""
    mentioned_in: dict[str, list[int]] = defaultdict(list)
    for index, rule in enumerate(rules):
        for name in names_in(rule):
            mentioned_in[name].append(index)

    known: dict[str, Point] = {}
    conflicts: list = []
    queue = deque(range(len(rules)))
    queued = set(queue)
    while queue:
        index = queue.popleft()
        queued.discard(index)
        for name, point in facts_from(rules[index], known):
            if name not in known:
                known[name] = point
                for other in mentioned_in[name]:
                    if other not in queued:
                        queue.append(other)
                        queued.add(other)
            elif known[name] != point:
                conflicts.append((name, known[name], point, index))
    return known, conflicts


def solve_passes(rules: list[Rule]) -> tuple[dict[str, Point], list]:
    """Method 2 (cross-check): sweep through ALL instructions (last to first)
    again and again until a whole sweep learns nothing new, then audit them."""
    known: dict[str, Point] = {}
    learned = True
    while learned:
        learned = False
        for rule in reversed(rules):
            for name, point in facts_from(rule, known):
                if name not in known:
                    known[name] = point
                    learned = True

    conflicts = []
    for index, rule in enumerate(rules):
        for name, point in facts_from(rule, known):
            if known[name] != point:
                conflicts.append((name, known[name], point, index))
    return known, conflicts


def as_text(point: Point) -> str:
    """Format as x,y, the same way the puzzle writes coordinates."""
    x, y = point
    if x.denominator != 1 or y.denominator != 1:
        return f"{x},{y} (not whole numbers!)"
    return f"{x},{y}"


def run_examples() -> None:
    """Check both methods against the example given in the puzzle."""
    example = """A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B"""
    rules = parse(example)
    expected = (Fraction(10185), Fraction(13797))
    for solve in (solve_worklist, solve_passes):
        known, conflicts = solve(rules)
        assert known[TARGET] == expected and not conflicts
    print("Examples passed.")


def report(label: str, known: dict[str, Point], conflicts: list) -> None:
    """Print the answer and any contradictions found."""
    if TARGET in known:
        print(f"Answer ({label}):", as_text(known[TARGET]))
    else:
        print(f"Answer ({label}): {TARGET} could not be worked out")
    print(f"   conflicts found: {len(conflicts)}")
    for name, first, second, index in conflicts[:5]:
        print(f"   {name}: {as_text(first)} vs {as_text(second)} (instruction {index + 1})")


def main() -> None:
    run_examples()

    rules = parse(INPUT_FILE.read_text())
    names = {name for rule in rules for name in names_in(rule)}
    print(f"Instructions: {len(rules)}, locations named: {len(names)}")

    known1, conflicts1 = solve_worklist(rules)
    known2, conflicts2 = solve_passes(rules)
    print(f"Locations worked out: {len(known1)} (method 1), {len(known2)} (method 2)")
    report("method 1", known1, conflicts1)
    report("method 2", known2, conflicts2)


if __name__ == "__main__":
    main()