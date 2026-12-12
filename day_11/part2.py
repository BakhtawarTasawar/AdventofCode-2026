from pathlib import Path
from collections import namedtuple
import re
import sys

# Advent of Code 2026
# Day 11: Sprawling Warehouse - Part 2

INPUT_FILE = (
    Path("/content/input.txt")
    if Path("/content/input.txt").exists()
    else Path(__file__).resolve().with_name("input.txt")
)
TARGET = 2026

Node = namedtuple("Node", "left right lo hi count height")


def singleton(x):
    """Create a set containing exactly one integer."""
    return (Node(None, None, x, x, 1, 1), 1, 0)


def transform(t, a, b):
    """Apply the transformation x -> a*x + b."""
    if t is None:
        return None

    node, s, d = t
    return (node, a * s, a * d + b)


def lo(t):
    """Smallest integer in the set."""
    n, s, d = t
    return (n.lo if s == 1 else -n.hi) + d


def hi(t):
    """Largest integer in the set."""
    n, s, d = t
    return (n.hi if s == 1 else -n.lo) + d


def height(t):
    return t[0].height if t else 0


def count(t):
    """Count all distinct integers in the set."""
    return t[0].count if t else 0


def children(t):
    """Get the transformed children in sorted order."""
    n, s, d = t

    left = transform(n.left, s, d)
    right = transform(n.right, s, d)

    return (left, right) if s == 1 else (right, left)


def make(left, right):
    """Combine two ordered, non-overlapping sets."""
    if left is None:
        return right

    if right is None:
        return left

    return (
        Node(
            left,
            right,
            lo(left),
            hi(right),
            count(left) + count(right),
            1 + max(height(left), height(right))
        ),
        1,
        0
    )


def balance(left, right):
    """Keep the tree balanced for efficient operations."""

    if height(left) > height(right) + 1:
        a, b = children(left)

        if height(a) >= height(b):
            return make(a, make(b, right))

        c, d = children(b)
        return make(make(a, c), make(d, right))

    if height(right) > height(left) + 1:
        a, b = children(right)

        if height(b) >= height(a):
            return make(make(left, a), b)

        c, d = children(a)
        return make(make(left, c), make(d, b))

    return make(left, right)


def join(left, right):
    """Join two ordered sets while maintaining balance."""

    if left is None:
        return right

    if right is None:
        return left

    if height(left) > height(right) + 1:
        a, b = children(left)
        return balance(a, join(b, right))

    if height(right) > height(left) + 1:
        a, b = children(right)
        return balance(join(left, a), b)

    return make(left, right)


def split(t, k):
    """Split a set into values below k and values >= k."""

    if t is None:
        return None, None

    if hi(t) < k:
        return t, None

    if lo(t) >= k:
        return None, t

    left, right = children(t)

    if hi(left) >= k:
        a, b = split(left, k)
        return a, join(b, right)

    a, b = split(right, k)
    return join(left, a), b


def parse(text):
    """Parse all assembly instructions and conditions."""

    pattern = re.compile(
        r"acc\s*=\s*(?:acc\s*\+\s*([+-]?\d+)|"
        r"([+-]?\d+)\s*-\s*acc)"
        r"(?:\s+if\s+acc\s*([<>])\s*([+-]?\d+))?"
    )

    instructions = []

    for line_number, line in enumerate(text.splitlines(), 1):

        line = line.strip()

        if not line:
            continue

        match = pattern.fullmatch(line)

        if not match:
            raise ValueError(
                f"Invalid instruction at line {line_number}: {line}"
            )

        addition, reflection, operator, threshold = match.groups()

        if addition is not None:
            a, b = 1, int(addition)
        else:
            a, b = -1, int(reflection)

        instructions.append(
            (
                a,
                b,
                operator,
                int(threshold) if threshold is not None else None
            )
        )

    return instructions


def execute_program(instructions, acc):
    """Execute the original program for Part 1 verification."""

    for a, b, operator, threshold in instructions:

        if (
            operator is None
            or (operator == "<" and acc < threshold)
            or (operator == ">" and acc > threshold)
        ):
            acc = a * acc + b

    return acc


def reverse_count(instructions, target=2026):
    """Count every initial accumulator that produces the target."""

    t = singleton(target)

    # Process instructions backwards
    for a, b, operator, threshold in reversed(instructions):

        # Inverse of x -> a*x + b
        inverse = transform(t, a, -a * b)

        if operator is None:

            # Unconditional instruction
            t = inverse

        elif operator == "<":

            # Instruction executed when acc < threshold
            active, _ = split(inverse, threshold)

            # Instruction skipped when acc >= threshold
            _, inactive = split(t, threshold)

            t = join(active, inactive)

        elif operator == ">":

            # Instruction skipped when acc <= threshold
            inactive, _ = split(t, threshold + 1)

            # Instruction executed when acc > threshold
            _, active = split(inverse, threshold + 1)

            t = join(inactive, active)

        if t is None:
            return 0

    return count(t)


def run_examples():
    """Verify both parts against the supplied puzzle example."""

    example = """acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359"""

    instructions = parse(example)

    part1 = execute_program(instructions, TARGET)
    part2 = reverse_count(instructions, TARGET)

    assert part1 == 3545, f"Part 1 example failed: {part1}"
    assert part2 == 40, f"Part 2 example failed: {part2}"

    print("All example tests passed.")
    print("Part 1 example:", part1)
    print("Part 2 example:", part2)


def main():

    run_examples()

    print("\nReading:", INPUT_FILE)

    instructions = parse(INPUT_FILE.read_text())

    sys.setrecursionlimit(
        max(10000, 2 * len(instructions) + 100)
    )

    print("Total instructions:", len(instructions))

    # Part 1 result, shown as a sanity check
    part1 = execute_program(instructions, TARGET)
    print("Part 1 result:", part1)

    # Calculate Part 2
    answer = reverse_count(instructions, TARGET)

    print("\n" + "=" * 55)
    print("Advent of Code 2026 - Day 11 - Part 2")
    print("Target item number:", TARGET)
    print("Answer:", answer)
    print("=" * 55)


if __name__ == "__main__":
    main()