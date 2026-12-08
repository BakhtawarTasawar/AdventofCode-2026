# Advent of Code 2026

My solutions to the [Advent of Code 2026](https://adventofcode.com/2026) puzzles, written in Python 3.

## Progress

| Day | Puzzle | Part 1 | Part 2 |
|-----|--------|:------:|:------:|
| 1 | [Dusty Shed](https://adventofcode.com/2026/day/1) | ⭐ | ⭐ |
| 2 | [Fulminating Farmland](https://adventofcode.com/2026/day/2) | ⭐ | ⭐ |
| 3 | [Foggy Forest](https://adventofcode.com/2026/day/3) | ⭐ | ⭐ |
| 4 | [Perilous Pier](https://adventofcode.com/2026/day/4) | ⭐ | ⭐ |
| 5 | [Rhythmic Factory](https://adventofcode.com/2026/day/5) | ⭐ | ⭐ |
| 6 | [Obscured Airfield](https://adventofcode.com/2026/day/6) | ⭐ | ⭐ |
| 7 | [Lava Flows](https://adventofcode.com/2026/day/7) | ⭐ | ⭐ |
| 8 | [Word Pass](https://adventofcode.com/2026/day/8) | ⭐ | ⭐ |

_The table is updated as I solve each day._

## Approach

- **Day 1 – Dusty Shed:** Part 1 counts how often each ID appears with `collections.Counter` and multiplies the three most common IDs. Part 2 does the same for the three least common. The code checks for ties at the boundary, so the answer is never ambiguous.
- **Day 2 – Fulminating Farmland:** Part 1 uses modular arithmetic to measure distances around a repeating cycle of six colors. Part 2 uses a greedy strategy that picks the longest available move at each step.
- **Day 3 – Foggy Forest:** Part 1 stores tree positions in a set and counts grid-aligned squares by their top-left corner. Part 2 rotates an edge vector by 90° to find tilted squares.
- **Day 4 – Perilous Pier:** Part 1 finds the shortest repeating instruction list for each barcode by testing repeat lengths and checking that known colors in the same slot never conflict. Part 2 applies the same idea to the one long barcode.
- **Day 5 – Rhythmic Factory:** Part 1 grows a set of reachable numbers one button press at a time, up to three presses. Part 2 removes the press limit and adds a four-digit screen cap, using a queue-based search until no new number appears.
- **Day 6 – Obscured Airfield:** Part 1 treats the wiring list as a graph, finds the four corner lights, and locates the middle by distance from the corners. Part 2 uses three lights with known coordinates to work out how the grid is rotated, flipped and scaled.
- **Day 7 – Lava Flows:** Part 1 treats each instruction as a true fact about positions and uses it forwards and backwards until `SHOVEL` is determined. Part 2 solves all instructions together as exact equations to find `X`.
- **Day 8 – Word Pass:** Part 1 builds the extended string step by step as the puzzle describes. Part 2 adds 10^14 to the start position, so each letter is traced back through the earlier steps instead of building the string.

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
├── day_03/
│   ├── part1.py
│   └── part2.py
├── day_04/
│   ├── part1.py
│   └── part2.py
├── day_05/
│   ├── part1.py
│   └── part2.py
├── day_06/
│   ├── part1.py
│   └── part2.py
├── day_07/
│   ├── part1.py
│   └── part2.py
├── day_08/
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