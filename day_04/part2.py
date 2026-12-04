"""Advent of Code 2026 - Day 4: Perilous Pier (Part 2)
Puzzle: https://adventofcode.com/2026/day/4

Part 2: the whole input is really ONE long barcode. Remove the newlines
and find the fewest instructions needed to print it.
"""

from pathlib import Path

INPUT_FILE = Path(__file__).with_name("input.txt")
VALID = set("roygbv?")


def parse(text: str) -> str:
    """Join all lines into one long barcode (removes every newline and space)."""
    return "".join(text.split())


def fewest_instructions(barcode: str) -> int:
    """Method 1: smallest repeat length p where known colors never conflict.

    Position i of the printed barcode always uses instruction (i % p),
    so all known colors that share the same (i % p) must be the same.
    """
    for p in range(1, len(barcode) + 1):
        slots: list[str | None] = [None] * p
        fits = True
        for i, color in enumerate(barcode):
            if color == "?":
                continue
            slot = i % p
            if slots[slot] is None:
                slots[slot] = color
            elif slots[slot] != color:
                fits = False
                break
        if fits:
            return p
    return len(barcode)


def fewest_instructions_v2(barcode: str) -> int:
    """Method 2 (cross-check): for each slot, collect its colors with slicing."""
    for p in range(1, len(barcode) + 1):
        if all(len(set(barcode[slot::p]) - {"?"}) <= 1 for slot in range(p)):
            return p
    return len(barcode)


def run_examples() -> None:
    """Check both methods against the example given in the puzzle."""
    document = """rro??
?g
?g???
??r?????
??g?
??
yy?v?o
???v
b?g??
?y??v?or
????r?o
??
?????
?r??v?r"""
    barcode = parse(document)
    assert barcode == "rro???g?g?????r???????g???yy?v?o???vb?g???y??v?or????r?o????????r??v?r"
    assert fewest_instructions(barcode) == 16
    assert fewest_instructions_v2(barcode) == 16
    print("Examples passed.")


def main() -> None:
    run_examples()

    barcode = parse(INPUT_FILE.read_text())

    invalid = set(barcode) - VALID
    if invalid:
        raise SystemExit(f"error: invalid characters in input: {sorted(invalid)}")

    print(f"Barcode length: {len(barcode)}")
    print("Answer (method 1):", fewest_instructions(barcode))
    print("Answer (method 2):", fewest_instructions_v2(barcode))


if __name__ == "__main__":
    main()