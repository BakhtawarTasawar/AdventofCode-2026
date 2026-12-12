# Advent of Code 2026

A collection of Python 3 solutions and algorithmic notes for [Advent of Code 2026](https://adventofcode.com/2026), an annual programming challenge created by Eric Wastl.

## Results

| Metric | Result |
| :--- | :--- |
| Event completion | 12 / 12 days |
| Stars earned | 24 / 24 ⭐ |
| Pakistan community leaderboard (local score) | **3rd place** |
| Local score | **4,719 points** |

![Advent of Code 2026 Pakistan community leaderboard showing Bakhtawar Tasawar in third place with 4,719 points and all 24 stars](assets/leaderboard.webp)

*Leaderboard snapshot, December 12, 2026. The ranking is specific to the Pakistan community's private leaderboard, not a national or global ranking.*

## Progress

| Day | Puzzle | Part 1 | Part 2 |
| :---: | :--- | :---: | :---: |
| 01 | [Dusty Shed](https://adventofcode.com/2026/day/1) | ⭐ | ⭐ |
| 02 | [Fulminating Farmland](https://adventofcode.com/2026/day/2) | ⭐ | ⭐ |
| 03 | [Foggy Forest](https://adventofcode.com/2026/day/3) | ⭐ | ⭐ |
| 04 | [Perilous Pier](https://adventofcode.com/2026/day/4) | ⭐ | ⭐ |
| 05 | [Rhythmic Factory](https://adventofcode.com/2026/day/5) | ⭐ | ⭐ |
| 06 | [Obscured Airfield](https://adventofcode.com/2026/day/6) | ⭐ | ⭐ |
| 07 | [Lava Flows](https://adventofcode.com/2026/day/7) | ⭐ | ⭐ |
| 08 | [Word Pass](https://adventofcode.com/2026/day/8) | ⭐ | ⭐ |
| 09 | [Peaceful Parlor](https://adventofcode.com/2026/day/9) | ⭐ | ⭐ |
| 10 | [Icy Expanse](https://adventofcode.com/2026/day/10) | ⭐ | ⭐ |
| 11 | [Sprawling Warehouse](https://adventofcode.com/2026/day/11) | ⭐ | ⭐ |
| 12 | [Unfathomable Workshop](https://adventofcode.com/2026/day/12) | ⭐ | ⭐ |

Day 12, Part 2 is the final event-completion action on the Advent of Code website and does not require a separate computational solution.

## Algorithmic approaches

| Day | Part 1 | Part 2 |
| :---: | :--- | :--- |
| 01 | Frequency counting with `collections.Counter` | Selection of the least frequent IDs |
| 02 | Modular arithmetic on a repeating color cycle | Greedy selection of available moves |
| 03 | Set-based detection of axis-aligned squares | Vector rotation and coordinate lookups for tilted squares |
| 04 | Periodicity detection with consistency checks | Periodicity analysis of an extended barcode |
| 05 | Bounded exploration of reachable numeric states | Breadth-first search of a finite state space |
| 06 | Graph traversal and distance-based identification of grid positions | Coordinate reconstruction from reference points |
| 07 | Constraint propagation using forward and inverse operations | Exact equation solving |
| 08 | Direct string construction | Reverse index tracing to avoid constructing an enormous string |
| 09 | Constraint propagation across adjacent trace tiles | Disjoint-set union to prevent premature cycles, with exact search when needed |
| 10 | Breadth-first search and minimum-cost matching | A* search with precomputed pattern distances for broadcast movements |
| 11 | Simulation of a conditional instruction set | Reverse execution and compressed balanced-tree representation of possible inputs |
| 12 | Hierarchical graph compression and Dijkstra's shortest-path algorithm | Event completion; no additional code required |

## Learning outcomes

- Algorithm design, graph traversal, search strategies, and constraint-based reasoning.
- Efficient representations for large state spaces and recursively defined structures.
- Input validation, testing with known examples, and cross-checking results where practical.
- Evaluating computational efficiency instead of relying on brute-force enumeration.

## Repository structure

```text
AdventofCode-2026/
├── README.md
├── .gitignore
├── assets/
│   └── leaderboard.webp
├── day_01/
│   ├── part1.py
│   └── part2.py
├── day_02/
│   ├── part1.py
│   └── part2.py
├── ...
├── day_11/
│   ├── part1.py
│   └── part2.py
└── day_12/
    └── part1.py
```

The layout above illustrates the solution files. Day 12, Part 2 does not require a script.

## Running the solutions

Use Python 3 and obtain your own puzzle input from the corresponding day's official Advent of Code page. Save it as `input.txt` in the day folder.

For example, from the repository root:

```bash
cd day_01
python part1.py
python part2.py
```

If a script is configured for Google Colab, replace its input path with the following when using a local Python installation:

```python
INPUT_FILE = Path(__file__).resolve().with_name("input.txt")
```

For Google Colab, upload your input file and use:

```python
INPUT_FILE = Path("/content/input.txt")
```

Install any additional dependencies required by the individual script, if applicable. Puzzle inputs and puzzle statements are not included; please obtain them from the official event website.

## Acknowledgments

- [Eric Wastl](https://adventofcode.com/2026/about), creator of Advent of Code.
- - [Muhammad Saad Siddique](https://github.com/MuhammadSaadSiddique)  for organizing the Pakistan community leaderboard.
- The Advent of Code community for encouraging learning and computational problem-solving.

