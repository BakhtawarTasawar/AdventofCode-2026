"""Advent of Code 2026 - Day 4: Perilous Pier
Puzzle: https://adventofcode.com/2026/day/4

Part 1: for each barcode (with unreadable '?' colors), find the fewest
instructions the printer needs, then add up all the results.
"""

from pathlib import Path

INPUT_FILE = Path(__file__).with_name("input.txt")
VALID = set("roygbv?")


def parse(text: str) -> list[str]:
    """One barcode per line; blank lines are ignored."""
    return [line.strip() for line in text.splitlines() if line.strip()]


def fewest_instructions(barcode: str) -> int:
    """Method 1: smallest repeat length p where known colors never conflict.

    Position i of the printed barcode always uses instruction (i % p),
    so all known colors that share the same (i % p) must be the same.
    """
    for p in range(1, len(barcode) + 1):
        slot_color: dict[int, str] = {}
        fits = True
        for i, color in enumerate(barcode):
            if color == "?":
                continue
            if slot_color.setdefault(i % p, color) != color:
                fits = False
                break
        if fits:
            return p
    return len(barcode)


def fewest_instructions_v2(barcode: str) -> int:
    """Method 2 (cross-check): build the instructions, print them, compare."""
    n = len(barcode)
    for p in range(1, n + 1):
        instructions = []
        for slot in range(p):
            known = [barcode[i] for i in range(slot, n, p) if barcode[i] != "?"]
            instructions.append(known[0] if known else "r")  # any color is fine
        printed = (instructions * (n // p + 1))[:n]
        if all(b == "?" or b == s for b, s in zip(barcode, printed)):
            return p
    return n


def run_examples() -> None:
    """Check both methods against the examples given in the puzzle."""
    examples = [
        ("rgbrgbrgbr", 3),
        ("?rv", 2),
        ("o??v???y", 5),
        ("??bg?v??", 4),
        ("??b?????", 1),
        ("???", 1),
    ]
    for barcode, expected in examples:
        assert fewest_instructions(barcode) == expected, barcode
        assert fewest_instructions_v2(barcode) == expected, barcode
    assert sum(fewest_instructions(b) for b, _ in examples) == 16
    print("Examples passed.")


def main() -> None:
    run_examples()

    barcodes = parse(INPUT_FILE.read_text())

    invalid = set("".join(barcodes)) - VALID
    if invalid:
        raise SystemExit(f"error: invalid characters in input: {sorted(invalid)}")

    print(f"Barcodes: {len(barcodes)}")
    print("Answer (method 1):", sum(fewest_instructions(b) for b in barcodes))
    print("Answer (method 2):", sum(fewest_instructions_v2(b) for b in barcodes))


if __name__ == "__main__":
    main()