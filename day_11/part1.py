"""Advent of Code 2026 - Day 11: Sprawling Warehouse
Puzzle: https://adventofcode.com/2026/day/11

Part 1: run the logistics program on item number 2026 and report the final
value of the accumulator.
"""

import re
from pathlib import Path

ITEM = 2026


def find_input_file() -> Path:
    """The input file: next to this script, or (in Colab) the uploaded file in /content
    whose lines are all instructions starting with 'acc ='."""
    if "__file__" in globals():
        return Path(__file__).with_name("input.txt")
    for path in sorted(Path("/content").glob("*.txt")):
        lines = [line for line in path.read_text().splitlines() if line.strip()]
        if lines and all(line.startswith("acc =") for line in lines):
            return path
    raise FileNotFoundError("no Day 11 input found in /content (a file whose lines start with 'acc =')")


INPUT_FILE = find_input_file()

ADD = re.compile(r"^acc = acc \+ (-?\d+)(?: if acc ([<>]) (-?\d+))?$")
SUBTRACT = re.compile(r"^acc = (-?\d+) - acc(?: if acc ([<>]) (-?\d+))?$")

Instruction = tuple  # (kind, number, condition) where condition is None or (symbol, limit)


def parse(text: str) -> list[Instruction]:
    """Turn each line into ('add' | 'sub', X, condition)."""
    program: list[Instruction] = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if match := ADD.match(line):
            kind = "add"
        elif match := SUBTRACT.match(line):
            kind = "sub"
        else:
            raise ValueError(f"cannot read line: {line!r}")
        condition = (match[2], int(match[3])) if match[2] else None
        program.append((kind, int(match[1]), condition))
    return program


def run(program: list[Instruction], acc: int) -> int:
    """Method 1: run each instruction in order."""
    for kind, number, condition in program:
        if condition is not None:
            symbol, limit = condition
            if symbol == "<" and not acc < limit:
                continue
            if symbol == ">" and not acc > limit:
                continue
        acc = acc + number if kind == "add" else number - acc
    return acc


def run_by_words(text: str, acc: int) -> int:
    """Method 2 (cross-check): read each line word by word instead of with patterns."""
    for line in text.splitlines():
        words = line.split()
        if not words:
            continue
        if words[:2] != ["acc", "="]:
            raise ValueError(f"cannot read line: {line!r}")
        if len(words) > 5:                               # a condition: ... if acc < Y
            assert words[5:7] == ["if", "acc"] and words[7] in "<>" and len(words) == 9
            limit = int(words[8])
            if (words[7] == "<" and not acc < limit) or (words[7] == ">" and not acc > limit):
                continue
        if words[2] == "acc":                            # acc = acc + X
            assert words[3] == "+"
            acc = acc + int(words[4])
        else:                                            # acc = X - acc
            assert words[3] == "-" and words[4] == "acc"
            acc = int(words[2]) - acc
    return acc


def run_examples() -> None:
    """Check both methods against the examples given in the puzzle."""
    assert run(parse("acc = acc + -3"), 11) == 8
    assert run(parse("acc = 93 - acc"), 8) == 85
    assert run(parse("acc = acc + 10 if acc < 100"), 90) == 100
    assert run(parse("acc = acc + 10 if acc < 100"), 100) == 100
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
    assert run(parse(example), ITEM) == 3545
    assert run_by_words(example, ITEM) == 3545
    print("Examples passed.")


def main() -> None:
    run_examples()

    print("Reading:", INPUT_FILE)
    text = INPUT_FILE.read_text()
    program = parse(text)
    print(f"Instructions: {len(program)}")
    print("Answer (method 1):", run(program, ITEM))
    print("Answer (method 2):", run_by_words(text, ITEM))


if __name__ == "__main__":
    main()