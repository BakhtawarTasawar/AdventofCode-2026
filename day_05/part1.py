"""Advent of Code 2026 - Day 5: Rhythmic Factory
Puzzle: https://adventofcode.com/2026/day/5

Part 1: starting from 0 on a fancy microwave, find every number reachable
with at most three button presses and add up the distinct numbers.
"""

import re
from itertools import product
from pathlib import Path

INPUT_FILE = Path(__file__).with_name("input.txt")

Button = tuple


def parse(text: str) -> list[Button]:
    """Turn the button list into small tuples, e.g. ('mul', 9)."""
    tokens = re.findall(r"\[([^\]]+)\]", text) or text.split()
    buttons: list[Button] = []
    for token in tokens:
        token = token.strip()
        if token == "oct":
            buttons.append(("oct",))
        elif token == "bksp":
            buttons.append(("bksp",))
        elif token.startswith("*"):
            buttons.append(("mul", int(token[1:])))
        elif token.startswith("/"):
            divisor = int(token[1:])
            if divisor == 0:
                raise SystemExit(f"error: division by zero button: [{token}]")
            buttons.append(("div", divisor))
        elif "->" in token:
            old, new = token.split("->")
            buttons.append(("replace", old, new))
        else:
            int(token)  # raises an error if this is not a number
            buttons.append(("append", token))
    return buttons


def press(value: int, button: Button) -> int:
    """The number shown after pressing one button."""
    kind = button[0]
    if kind == "append":
        return int(button[1]) if value == 0 else int(str(value) + button[1])
    if kind == "mul":
        return value * button[1]
    if kind == "div":
        return value // button[1]
    if kind == "replace":
        return int(str(value).replace(button[1], button[2]))
    if kind == "oct":
        return int(format(value, "o"))
    if kind == "bksp":
        return value // 10
    raise ValueError(f"unknown button: {button}")


def reachable_steps(buttons: list[Button]) -> set[int]:
    """Method 1: grow the set of reachable numbers one press at a time."""
    seen = {0}
    frontier = {0}
    for _ in range(PRESSES):
        frontier = {press(value, button) for value in frontier for button in buttons}
        seen |= frontier
    return seen


def reachable_sequences(buttons: list[Button]) -> set[int]:
    """Method 2 (cross-check): try every possible sequence of presses."""
    seen = {0}
    for length in range(1, PRESSES + 1):
        for sequence in product(buttons, repeat=length):
            value = 0
            for button in sequence:
                value = press(value, button)
            seen.add(value)
    return seen


def run_examples() -> None:
    """Check against the example given in the puzzle."""
    buttons = parse("[9] [*9] [/2] [1->9] [oct] [bksp]")
    expected = {0, 1, 2, 4, 5, 8, 9, 11, 13, 36, 40, 49, 81, 89,
                99, 119, 121, 143, 729, 819, 891, 999}
    assert reachable_steps(buttons) == expected
    assert reachable_sequences(buttons) == expected
    assert sum(expected) == 4268
    print("Examples passed.")


def main() -> None:
    run_examples()

    buttons = parse(INPUT_FILE.read_text())
    print(f"Buttons ({len(buttons)}):", buttons)

    print("Answer (method 1):", sum(reachable_steps(buttons)))
    print("Answer (method 2):", sum(reachable_sequences(buttons)))


if __name__ == "__main__":
    main()