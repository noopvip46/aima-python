# ITML601 Capstone, card P1: Search and Heuristics

Extension of [aima-python](https://github.com/aimacode/aima-python) (MIT licence), pinned at commit **`f104e03`**. CPU only.

`aima/` and `tests/` are not modified:

```bash
git diff --stat f104e03 -- aima tests     # prints nothing
```

## Notebooks (in `notebooks/`)

| Phase | Notebook | What it does |
|---|---|---|
| Reproduce | `Baseline Reproduction - A*.ipynb` | Repository A\* with the Manhattan function from `search.ipynb` on the 8-Puzzle |
| Reproduce | `Baseline Reproduction - Alpha-Beta.ipynb` | Repository `alpha_beta_search` on Tic-Tac-Toe |
| Extension | `Extension Phase - 15-Puzzle.ipynb` | A\*, IDA\* and RBFS with Manhattan distance and Linear Conflict on the 8-Puzzle and 15-Puzzle |

The search algorithms and `EightPuzzle` come from the repository. `FifteenPuzzle`, the Linear Conflict heuristic and the experiment code are in the notebooks.

## Setup

```bash
# 1. Get this repository
git clone https://github.com/noopvip46/aima-python.git
cd aima-python

# 2. Create the environment with Python 3.11
python3.11 -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements-p1.txt

# 3. Open the notebooks
cd notebooks
jupyter lab
```

Run each notebook with **Run All Cells**, in the order of the table above.

Running them **overwrites** the committed files in `notebooks/logs/` and `notebooks/figures/`. Use `git restore notebooks` to get the committed results back.

## Seeds

| Where | Value | What it fixes |
|---|---|---|
| Alpha-Beta baseline | `random.seed(0)` | random-player games |
| 15-Puzzle notebook | `SEED = 0` | 10 instances per puzzle size, random walks of 5 to 15 moves from the goal |

The searches themselves are deterministic.

## Hardware and software of the committed results

| Item | Value |
|---|---|
| Python | 3.11.0 |
| Operating system | macOS 12.7.6 |
| Processor | Intel, x86_64 |

Source: `notebooks/logs/`.

## Recorded results

| Check | Value |
|---|---|
| Baseline A\*, 8-Puzzle | 16 expanded, 46 generated, 17 goal tests |
| Alpha-Beta, empty board | 10,967 expanded, 18,296 generated |
| Alpha-Beta, custom board | 3 expanded, 5 generated |

Node counts should not depend on the machine. Runtimes will.

## Measurement method

- Time: `timeit`, mean of 7 runs of one search each, without instrumentation.
- Memory: `tracemalloc` peak of Python allocations in one separate search.

## Where the results are

```
notebooks/logs/       experiment logs and CSV tables
notebooks/figures/    charts
```

## Attribution

Base repository: https://github.com/aimacode/aima-python, MIT licence (see `LICENSE`), commit `f104e03`. Code by Peter Norvig and contributors. The authors of the project notebooks are recorded in the git history.
