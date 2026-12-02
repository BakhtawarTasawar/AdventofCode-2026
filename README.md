# Advent of Code 2026

My solutions to the [Advent of Code 2026](https://adventofcode.com/2026) puzzles, written in Python 3.

I'm using this repository to practise Python, improve my problem-solving skills, and learn through daily coding challenges.

## Progress

| Day | Puzzle | Part 1 | Part 2 |
|-----|--------|:------:|:------:|
| 1 | [Dusty Shed](https://adventofcode.com/2026/day/1) | ⭐ | ⭐ |
| 2 | [Fulminating Farmland](https://adventofcode.com/2026/day/2) | ⭐ | ⭐ |
| 3 | [Day 3](https://adventofcode.com/2026/day/3) | – | – |

_The table is updated as I solve each day._

## Approach

- **Day 1 – Dusty Shed:** counting how often each ID appears with `collections.Counter`, then picking the most and least common IDs. The code checks for ties at the boundary so the answer is never ambiguous.
- **Day 2 – Fulminating Farmland:** modular arithmetic to measure distances around a repeating cycle of six colors, and a greedy strategy that chooses the longest available move at each step.

## What I'm learning

- Reading input from a file and validating it before trusting the results.
- Testing each solution on the puzzle's own examples before running the real input.
- Cross-checking a result with a second method when something looks wrong.

## Repository structure

```text
AdventofCode-2026/
├── README.md
├── .gitignore
├── day_01/
│   ├── part1.py
│   └── part2.py
├── day_02/
│   ├── part1.py
│   └── part2.py
└── ...
```

## How to run

Place your puzzle input in the respective day folder as `input.txt`.

Run Part 1 and Part 2 separately:

```bash
cd day_01
python part1.py
python part2.py
```

Each day has separate Python files for Part 1 and Part 2. Both files use the same `input.txt` file.

## Notes

Puzzle inputs and puzzle texts are not included in this repository, because Advent of Code asks participants not to share them. Please use your own input from the [Advent of Code website](https://adventofcode.com/2026).