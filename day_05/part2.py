"""Advent of Code 2026 - Day 5: Rhythmic Factory (Part 2)
Puzzle: https://adventofcode.com/2026/day/5

Part 2: the microwave screen holds at most four digits (a button that would
exceed that does nothing). Find every number reachable with ANY number of
presses and add up the distinct numbers.
"""

import re
from collections import deque
from pathlib import Path

INPUT_FILE = Path(__file__).with_name("input.txt")
MAX_VALUE = 9999  # largest number a four-digit screen can show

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
    """The number shown after pressing one button (no screen limit yet)."""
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


def press_limited(value: int, button: Button) -> int:
    """Press a button, but do nothing if the result needs more than four digits."""
    result = press(value, button)
    return value if result > MAX_VALUE else result


def reachable_queue(buttons: list[Button]) -> set[int]:
    """Method 1: explore with a waiting line until no new number appears."""
    seen = {0}
    waiting = deque([0])
    while waiting:
        value = waiting.popleft()
        for button in buttons:
            new_value = press_limited(value, button)
            if new_value not in seen:
                seen.add(new_value)
                waiting.append(new_value)
    return seen


def reachable_rounds(buttons: list[Button]) -> set[int]:
    """Method 2 (cross-check): press every button on everything reached so far,
    and repeat until a whole round adds nothing new."""
    seen = {0}
    while True:
        grown = seen | {press_limited(v, b) for v in seen for b in buttons}
        if grown == seen:
            return seen
        seen = grown


def run_examples() -> None:
    """Check against the example given in the puzzle."""
    buttons = parse("[9] [*9] [/2] [1->9] [oct] [bksp]")
    assert press_limited(4096, ("mul", 2)) == 8192
    assert press_limited(8192, ("mul", 2)) == 8192
    assert sum(reachable_queue(buttons)) == 35332647
    assert sum(reachable_rounds(buttons)) == 35332647
    print("Examples passed.")


def main() -> None:
    run_examples()

    buttons = parse(INPUT_FILE.read_text())
    print(f"Buttons ({len(buttons)}):", buttons)

    first = reachable_queue(buttons)
    second = reachable_rounds(buttons)
    print(f"Reachable numbers: {len(first)}")
    print("Answer (method 1):", sum(first))
    print("Answer (method 2):", sum(second))


if __name__ == "__main__":
    main()