"""Advent of Code 2026 - Day 7: Lava Flows (Part 2)
Puzzle: https://adventofcode.com/2026/day/7

Part 2: the barrel was buried under the location named X.
Find the coordinates of X with the same instructions as Part 1.
Each instruction is a true fact about positions. Two methods are used: one-step
deduction, and exact solving of all instructions as simultaneous equations.
"""

import re
from collections import defaultdict, deque
from fractions import Fraction
from pathlib import Path

INPUT_FILE = Path(__file__).with_name("input.txt")
TARGET = "X"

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


def equation(rule: Rule, axis: int) -> tuple[dict[str, Fraction], Fraction]:
    """One instruction as an equation for one coordinate (axis 0 = x, 1 = y).

    at:      Z = a
    offset:  Y - X = d
    between: 2*Z - X - Y = 0
    """
    row: dict[str, Fraction] = defaultdict(Fraction)
    const = Fraction(0)
    if rule[0] == "at":
        row[rule[1]] += 1
        const = Fraction(rule[2][axis])
    elif rule[0] == "offset":
        _, y, x, delta = rule
        row[y] += 1
        row[x] -= 1
        const = Fraction(delta[axis])
    else:
        _, z, x, y = rule
        row[z] += 2
        row[x] -= 1
        row[y] -= 1
    return {name: c for name, c in row.items() if c != 0}, const


def solve_linear(rules: list[Rule]) -> tuple[dict[str, Point], int]:
    """Method 2: treat all instructions as simultaneous equations and solve
    them exactly (Gauss-Jordan elimination with fractions).

    A location is only reported if the equations pin it down completely.
    This can solve groups of locations that depend on each other, which
    one-at-a-time deduction cannot.
    """
    solved: list[dict[str, Fraction]] = [{}, {}]
    contradictions = 0
    for axis in (0, 1):
        pivots: dict[str, tuple[dict[str, Fraction], Fraction]] = {}
        for rule in rules:
            row, const = equation(rule, axis)
            # remove every already-solved variable from the new equation
            for var in list(row):
                if var in pivots and var in row:
                    factor = row.pop(var)
                    coeffs, known_const = pivots[var]
                    for other, c in coeffs.items():
                        if other != var:
                            new = row.get(other, Fraction(0)) - factor * c
                            if new == 0:
                                row.pop(other, None)
                            else:
                                row[other] = new
                    const -= factor * known_const
            if not row:
                if const != 0:
                    contradictions += 1
                continue
            # make the first remaining variable the new pivot
            var = next(iter(row))
            lead = row[var]
            row = {name: c / lead for name, c in row.items()}
            const /= lead
            for p, (coeffs, known_const) in pivots.items():
                if var in coeffs:
                    factor = coeffs.pop(var)
                    for other, c in row.items():
                        if other != var:
                            new = coeffs.get(other, Fraction(0)) - factor * c
                            if new == 0:
                                coeffs.pop(other, None)
                            else:
                                coeffs[other] = new
                    pivots[p] = (coeffs, known_const - factor * const)
            pivots[var] = (row, const)
        for var, (coeffs, value) in pivots.items():
            if len(coeffs) == 1:            # nothing else left: fully determined
                solved[axis][var] = value
    known = {name: (solved[0][name], solved[1][name])
             for name in solved[0] if name in solved[1]}
    return known, contradictions


def audit(rules: list[Rule], known: dict[str, Point]) -> int:
    """Count instructions that are violated by the solved positions."""
    violations = 0
    for rule in rules:
        if all(name in known for name in names_in(rule)):
            if any(known[name] != point for name, point in facts_from(rule, known)):
                violations += 1
    return violations


def group_of(rules: list[Rule], target: str) -> tuple[set[str], list[Rule]]:
    """All locations linked to `target` through instructions, and those instructions."""
    neighbors: dict[str, set[str]] = defaultdict(set)
    for rule in rules:
        names = names_in(rule)
        for name in names:
            neighbors[name].update(names)
    seen = {target}
    queue = deque([target])
    while queue:
        for other in neighbors[queue.popleft()]:
            if other not in seen:
                seen.add(other)
                queue.append(other)
    return seen, [r for r in rules if set(names_in(r)) <= seen]


def as_text(point: Point) -> str:
    """Format as x,y, the same way the puzzle writes coordinates."""
    x, y = point
    if x.denominator != 1 or y.denominator != 1:
        return f"{x},{y} (not whole numbers!)"
    return f"{x},{y}"


def run_examples() -> None:
    """Check both methods against the Part 1 example (SHOVEL) and a copy with an X."""
    example = """A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B"""
    rules = parse(example)
    for solve in (solve_worklist, solve_linear):
        known, conflicts = solve(rules)
        assert known["SHOVEL"] == (Fraction(10185), Fraction(13797)) and not conflicts
    # Practice target: X is +5,-5 from SHOVEL, so X must be at 10190,13792.
    rules = parse(example + "\nX is +5,-5 from SHOVEL")
    for solve in (solve_worklist, solve_linear):
        known, _ = solve(rules)
        assert known["X"] == (Fraction(10190), Fraction(13792))
    # Two locations that depend on each other: only equations can solve them.
    rules = parse("A is at 0,0\nB is at 300,300\nC is between A and D\n"
                  "D is between B and C\nX is +1,+2 from D")
    known, bad = solve_linear(rules)
    assert known["X"] == (Fraction(201), Fraction(202)) and bad == 0
    assert "X" not in solve_worklist(rules)[0]
    print("Examples passed.")


def main() -> None:
    run_examples()

    text = INPUT_FILE.read_text()
    rules = parse(text)
    names = {name for rule in rules for name in names_in(rule)}
    print(f"Instructions: {len(rules)}, locations named: {len(names)}")

    mentions = [line.strip() for line in text.splitlines()
                if re.search(rf"\b{TARGET}\b", line)]
    print(f"Lines mentioning {TARGET}: {len(mentions)}")
    for line in mentions[:10]:
        print("   ", line)

    group, group_rules = group_of(rules, TARGET) if TARGET in names else (set(), [])
    anchors = sum(1 for rule in group_rules if rule[0] == "at")
    print(f"Group linked to {TARGET}: {len(group)} locations, "
          f"{len(group_rules)} instructions, {anchors} with fixed coordinates")

    known1, conflicts1 = solve_worklist(rules)
    known2, contradictions = solve_linear(rules)
    print(f"Locations worked out: {len(known1)} (method 1), {len(known2)} (method 2)")
    print(f"Contradictions: {len(conflicts1)} (method 1), {contradictions} (method 2)")
    print(f"Instructions violated by method 2's positions: {audit(rules, known2)}")
    same = all(known2.get(name) == point for name, point in known1.items())
    print("Method 1 results all confirmed by method 2:", same)

    for label, known in (("method 1", known1), ("method 2", known2)):
        if TARGET in known:
            print(f"Answer ({label}):", as_text(known[TARGET]))
        else:
            print(f"Answer ({label}): {TARGET} could not be worked out")


if __name__ == "__main__":
    main()