"""Advent of Code 2026 - Day 8: Word Pass (Part 2)
Puzzle: https://adventofcode.com/2026/day/8

Part 2: the password start is 100000000000000 higher than the input says.
The string is far too long to build, so each letter is traced back through
the earlier steps instead.
"""

import re
from math import isqrt
from pathlib import Path

# Works in Google Colab (file uploaded to /content) and when run as a script.
INPUT_FILE = Path(__file__).with_name("input.txt")
START_BONUS = 100_000_000_000_000


def parse(text: str) -> tuple[str, int, int]:
    """Read the seed, the password start (counting from 1) and the password length."""
    seed = re.search(r"^\s*seed\s*:\s*([A-Za-z]+)\s*$", text, re.I | re.M)
    start = re.search(r"^\s*password start\s*:\s*(\d+)\s*$", text, re.I | re.M)
    length = re.search(r"^\s*password length\s*:\s*(\d+)\s*$", text, re.I | re.M)
    if not (seed and start and length):
        raise ValueError("could not find 'Seed', 'Password start' and 'Password length' lines")
    return seed[1], int(start[1]), int(length[1])


def total_length(seed_length: int, steps: int) -> int:
    """Length of the string after `steps` steps (each step N adds N letters)."""
    return seed_length + steps * (steps + 1) // 2


def step_by_formula(seed_length: int, position: int) -> int:
    """The step that created `position`, using a square-root formula."""
    step = max(1, (isqrt(8 * (position - seed_length) + 1) - 1) // 2)
    while total_length(seed_length, step) < position:
        step += 1
    while step > 1 and total_length(seed_length, step - 1) >= position:
        step -= 1
    return step


def step_by_search(seed_length: int, position: int) -> int:
    """The same thing, found by binary search (no formula, used as a cross-check)."""
    low, high = 1, 1
    while total_length(seed_length, high) < position:
        high *= 2
    while low < high:
        middle = (low + high) // 2
        if total_length(seed_length, middle) >= position:
            high = middle
        else:
            low = middle + 1
    return low


def letter_at(seed: str, position: int, find_step) -> str:
    """The letter at `position` (counting from 1) in the fully extended string.

    Each step adds a reversed copy of an earlier block, so a letter can be
    traced back to an earlier position, again and again, until it lands
    inside the seed.
    """
    seed_length = len(seed)
    while position > seed_length:
        step = find_step(seed_length, position)
        place = position - total_length(seed_length, step - 1)   # 1..step, inside the new block
        position = 2 * step - place                              # the block is reversed
    return seed[position - 1]


def password(seed: str, start: int, length: int, find_step) -> str:
    return "".join(letter_at(seed, p, find_step) for p in range(start, start + length))


def run_examples() -> None:
    """Check both methods against the examples given in the puzzle."""
    for find_step in (step_by_formula, step_by_search):
        assert password("abcde", 60, 8, find_step) == "dceacbed"                  # Part 1 example
        assert password("abcde", START_BONUS + 60, 8, find_step) == "edebcaac"    # Part 2 example
    print("Examples passed.")


def main() -> None:
    run_examples()

    seed, start, length = parse(INPUT_FILE.read_text())
    start += START_BONUS
    print(f"Seed length: {len(seed)}, new password start: {start}, password length: {length}")
    print("Answer (method 1):", password(seed, start, length, step_by_formula))
    print("Answer (method 2):", password(seed, start, length, step_by_search))


if __name__ == "__main__":
    main()