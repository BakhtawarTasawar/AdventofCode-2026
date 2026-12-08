"""Advent of Code 2026 - Day 8: Word Pass
Puzzle: https://adventofcode.com/2026/day/8

Part 1: extend a seed string step by step (copying N letters in reverse onto
the end at step N), then read the password from the finished string.
"""

import re
from math import isqrt
from pathlib import Path

INPUT_FILE = Path(__file__).with_name("input.txt")


def parse(text: str) -> tuple[str, int, int]:
    """Read the seed, the password start (counting from 1) and the password length."""
    seed = re.search(r"^\s*seed\s*:\s*([A-Za-z]+)\s*$", text, re.I | re.M)
    start = re.search(r"^\s*password start\s*:\s*(\d+)\s*$", text, re.I | re.M)
    length = re.search(r"^\s*password length\s*:\s*(\d+)\s*$", text, re.I | re.M)
    if not (seed and start and length):
        raise ValueError("could not find 'Seed', 'Password start' and 'Password length' lines")
    return seed[1], int(start[1]), int(length[1])


def password_by_building(seed: str, start: int, length: int) -> str:
    """Method 1: build the extended string exactly as the puzzle describes."""
    letters = list(seed)
    last_needed = start + length - 1
    step = 1
    while len(letters) < last_needed:
        if len(letters) < 2 * step - 1:
            raise ValueError(f"step {step} needs letters that do not exist yet")
        # N letters starting at the Nth letter, copied in reverse to the end
        letters.extend(reversed(letters[step - 1: 2 * step - 1]))
        step += 1
    return "".join(letters[start - 1: start - 1 + length])


def letter_at(seed: str, position: int) -> str:
    """Method 2: the letter at `position` (counting from 1), found without
    building the string. Each added letter is a reversed copy of an earlier one,
    so keep tracing it back until it lands inside the seed."""
    seed_length = len(seed)
    while position > seed_length:
        # which step created this position? (the smallest N with seed_length + N(N+1)/2 >= position)
        step = max(1, (isqrt(8 * (position - seed_length) + 1) - 1) // 2)
        while seed_length + step * (step + 1) // 2 < position:
            step += 1
        while step > 1 and seed_length + (step - 1) * step // 2 >= position:
            step -= 1
        place = position - (seed_length + (step - 1) * step // 2)   # 1..step, inside the new block
        position = 2 * step - place                                   # the block is reversed
    return seed[position - 1]


def password_by_tracing(seed: str, start: int, length: int) -> str:
    return "".join(letter_at(seed, position) for position in range(start, start + length))


def run_examples() -> None:
    """Check both methods against the example given in the puzzle."""
    assert password_by_building("abcde", 60, 8) == "dceacbed"
    assert password_by_tracing("abcde", 60, 8) == "dceacbed"
    print("Examples passed.")


def main() -> None:
    run_examples()

    seed, start, length = parse(INPUT_FILE.read_text())
    print(f"Seed length: {len(seed)}, password start: {start}, password length: {length}")
    print("Answer (method 1):", password_by_building(seed, start, length))
    print("Answer (method 2):", password_by_tracing(seed, start, length))


if __name__ == "__main__":
    main()