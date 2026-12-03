"""Advent of Code 2026 - Day 3: Foggy Forest (Part 2)
Puzzle: https://adventofcode.com/2026/day/3

Part 2: count squares of trees at ANY rotation, not just grid-aligned ones.
"""

from pathlib import Path

INPUT_FILE = Path(__file__).with_name("input.txt")


def parse(text: str) -> list[str]:
    """Turn the map text into a list of rows, ignoring blank lines."""
    return [line.strip() for line in text.splitlines() if line.strip()]


def tree_positions(grid: list[str]) -> list[tuple[int, int]]:
    """Return the (row, col) position of every tree."""
    return [
        (row, col)
        for row, line in enumerate(grid)
        for col, char in enumerate(line)
        if char == "#"
    ]


def count_squares_edges(grid: list[str]) -> int:
    """Method 1: two trees form one edge; check the other two corners."""
    trees = tree_positions(grid)
    tree_set = set(trees)

    count = 0
    for row1, col1 in trees:
        for row2, col2 in trees:
            d_row, d_col = row2 - row1, col2 - col1
            # Only one edge of each square points "down and right", so
            # this condition makes sure every square is counted once.
            if d_row > 0 and d_col >= 0:
                # Turning the edge by 90 degrees gives (-d_col, d_row).
                if (
                    (row1 - d_col, col1 + d_row) in tree_set
                    and (row2 - d_col, col2 + d_row) in tree_set
                ):
                    count += 1
    return count


def count_squares_diagonals(grid: list[str]) -> int:
    """Method 2: two trees form a diagonal; check the other two corners."""
    trees = tree_positions(grid)
    tree_set = set(trees)

    count = 0
    for i, (row1, col1) in enumerate(trees):
        for row2, col2 in trees[i + 1:]:
            d_row, d_col = row2 - row1, col2 - col1
            sum_row, sum_col = row1 + row2, col1 + col2
            # The other corners must land exactly on grid cells.
            if (sum_row - d_col) % 2 or (sum_col + d_row) % 2:
                continue
            corner_a = ((sum_row - d_col) // 2, (sum_col + d_row) // 2)
            corner_b = ((sum_row + d_col) // 2, (sum_col - d_row) // 2)
            if corner_a in tree_set and corner_b in tree_set:
                count += 1
    return count // 2  # every square has two diagonals


def run_examples() -> None:
    """Check both methods against the examples given in the puzzle."""
    examples = [
        ("#...#\n.....\n.....\n.....\n#...#", 1),
        (".#...\n....#\n.....\n#....\n...#.", 1),
        ("..#..\n.....\n#...#\n.....\n..#..", 1),
        ("....#..\n.......\n#......\n.......\n......#\n.......\n..#....", 1),
        ("#..#..#\n.......\n.......\n#..#..#\n.......\n.......\n#..#..#", 6),
        ("..#....\n....#..\n.#....#\n...#...\n#....#.\n..#....\n....#..", 6),
        ("#.###\n.##.#\n##.##\n.#.#.\n.##.#", 5),
        ("#######\n" * 6 + "#######", 196),
    ]
    for text, expected in examples:
        grid = parse(text)
        assert count_squares_edges(grid) == expected, text
        assert count_squares_diagonals(grid) == expected, text
    print("Examples passed.")


def main() -> None:
    run_examples()

    grid = parse(INPUT_FILE.read_text())

    invalid = set("".join(grid)) - {"#", "."}
    if invalid:
        raise SystemExit(f"error: invalid characters in map: {sorted(invalid)}")

    print(f"Map size: {len(grid)} rows x {len(grid[0])} columns")
    print(f"Trees: {len(tree_positions(grid))}")
    print("Answer (method 1):", count_squares_edges(grid))
    print("Answer (method 2):", count_squares_diagonals(grid))


if __name__ == "__main__":
    main()