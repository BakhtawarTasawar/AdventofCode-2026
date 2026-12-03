"""Advent of Code 2026 - Day 3: Foggy Forest
Puzzle: https://adventofcode.com/2026/day/3

Part 1: count the squares whose four corners are all trees.
"""

from pathlib import Path

INPUT_FILE = Path(__file__).with_name("input.txt")


def parse(text: str) -> list[str]:
    """Turn the map text into a list of rows, ignoring blank lines."""
    return [line.strip() for line in text.splitlines() if line.strip()]


def count_squares(grid: list[str]) -> int:
    """Count grid-aligned squares with a tree on each of the four corners."""
    trees = {
        (row, col)
        for row, line in enumerate(grid)
        for col, char in enumerate(line)
        if char == "#"
    }

    count = 0
    for row, col in trees:                      # each tree as a top-left corner
        biggest_side = min(len(grid) - row, len(grid[row]) - col) - 1
        for side in range(1, biggest_side + 1):
            if (
                (row, col + side) in trees
                and (row + side, col) in trees
                and (row + side, col + side) in trees
            ):
                count += 1
    return count


def run_examples() -> None:
    """Check the solution against the examples given in the puzzle."""
    examples = [
        ("#...#\n.....\n.....\n.....\n#...#", 1),
        (".#..#\n.....\n.....\n.#..#\n.....", 1),
        (".....\n.....\n.##..\n.##..\n.....", 1),
        ("#.###\n.##.#\n##.##\n.#.#.\n.##.#", 1),
        ("#..#\n.##.\n.##.\n#..#", 2),
        ("#...#\n.....\n..#.#\n.....\n#.#.#", 2),
        ("#...#..\n.......\n..#...#\n.......\n#...#..\n.......\n..#...#", 2),
        (".##..\n.##.#\n.....\n#.##.\n..##.", 2),
        ("#.#.#\n.....\n#.#.#\n.....\n#.#.#", 5),
        ("#####\n#####\n#####\n#####\n#####", 30),
    ]
    for text, expected in examples:
        assert count_squares(parse(text)) == expected, text
    print("Examples passed.")


def main() -> None:
    run_examples()

    text = INPUT_FILE.read_text()
    grid = parse(text)

    invalid = set("".join(grid)) - {"#", "."}
    if invalid:
        raise SystemExit(f"error: invalid characters in map: {sorted(invalid)}")

    print(f"Map size: {len(grid)} rows x {len(grid[0])} columns")
    print("Answer:", count_squares(grid))


if __name__ == "__main__":
    main()