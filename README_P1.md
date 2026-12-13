# ITML601 Capstone, card P1: Search and Heuristics

Extension of [aima-python](https://github.com/aimacode/aima-python) (MIT licence), pinned at commit **`f104e03`**. CPU only.

The original code in `aima/` is **not modified**. All additions are in `extensions/` and `notebooks/`. Check it yourself at any time:

```bash
git diff --stat f104e03 -- aima     # prints nothing when the original code is untouched
```

## What was done

| Phase | Notebook (in `notebooks/`) | What it does |
|---|---|---|
| Reproduce | `Baseline Reproduction - A.ipynb` | Repository A\* with the Manhattan function from `search.ipynb` on the 8-Puzzle: 16 expanded, 46 generated, 17 goal tests, same solution as the original |
| Reproduce | `Baseline Reproduction - Alpha-Beta.ipynb` | Repository `alpha_beta_search` on Tic-Tac-Toe, seed 0: 10,967 expanded / 18,296 generated from the empty board; 3 / 5 on the custom position |
| Tier 1 core | `Extension Phase - Tier 1 Linear Conflict.ipynb` | New admissible heuristic (Linear Conflict) for the 15-Puzzle, compared with Manhattan on node expansions and runtime using the repository's A\*. The same comparison on the 8-Puzzle |
| Advanced item | `Extension Phase - IDA vs RBFS.ipynb` | Repository IDA\* vs RBFS (and A\*), Manhattan vs Linear Conflict, same boards |

`Extension Phase - 15-Puzzle.ipynb` is an early exploratory notebook, superseded by the two notebooks above.

## What comes from the repository and what is ours

| Piece | Source |
|---|---|
| `astar_search`, `iterative_deepening_astar_search`, `recursive_best_first_search` | repository, `aima/search.py`, unmodified |
| `EightPuzzle`, `NPuzzle` (`size=4` is the 15-Puzzle), `InstrumentedProblem` | repository, unmodified |
| `manhattan_distance` (vectors) | repository, `aima/utils.py` |
| Timing | IPython `%timeit` (as in `search.ipynb`): one search per repeat, mean of 7 repeats, on the plain problem without `InstrumentedProblem` |
| Peak memory | `tracemalloc`, peak traced Python allocation of one separate search on the plain problem |
| `manhattan` for any board size, `linear_conflict` | ours, `extensions/puzzle_tools.py` |
| Seeded boards, node budget, resumable experiment loop | ours, `extensions/puzzle_tools.py` |

## Setup (exact steps)

Tested with **Python 3.10.12** (Linux aarch64) and **Python 3.10.22** (macOS arm64) and the package versions in `requirements-p1.txt`. The baseline notebooks were first produced on macOS with Python 3.11.0. Other Python versions were not tested here.

```bash
# 1. Get the code (use your own fork of aimacode/aima-python)
git clone https://github.com/<your-username>/aima-python.git
cd aima-python
git checkout f104e03                 # the pinned base commit
git switch -c p1-extension           # your work goes on a branch

# 2. Create the environment
python3 -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements-p1.txt

# 3. Check the original code is untouched (prints nothing)
git diff --stat f104e03 -- aima

# 4. Start Jupyter and open the notebooks in notebooks/
jupyter lab
```

Run the notebooks **in this order** (Run All Cells):

1. `Baseline Reproduction - A.ipynb`, `Baseline Reproduction - Alpha-Beta.ipynb` (seconds)
2. `Extension Phase - Tier 1 Linear Conflict.ipynb` (about 10 minutes)
3. `Extension Phase - IDA vs RBFS.ipynb` (about 15 to 20 minutes; it reads the boards and A\* results written by step 2)

The two long notebooks append one CSV row per finished run, so an interrupted run continues where it stopped when you run the experiment cell again. To start from scratch, delete `notebooks/logs/tier1_linear_conflict/` and `notebooks/logs/ida_vs_rbfs/` (delete the IDA\* folder whenever you delete the Tier 1 folder).

## Seeds

| Where | Value | What it fixes |
|---|---|---|
| Tier 1 and IDA vs RBFS notebooks, `SEED` | `604` | every benchmark board (random walks from the goal: 8-Puzzle walks of 10, 20, 30, 40 moves x 10 boards; 15-Puzzle x 8 boards). The IDA\* notebook asserts its boards equal the Tier 1 boards |
| Tier 1 notebook, 15-Puzzle admissibility check | `999` | the 900 check boards |
| Alpha-Beta baseline notebook | `0` | Tic-Tac-Toe random play |

The searches themselves are deterministic.

## What reproduces exactly and what does not

Node counts do not depend on the machine, so they should match exactly (runtimes and memory are measured in separate passes and are not part of this table):

| Check | Expected |
|---|---|
| Baseline A\*, notebook Manhattan | 16 expanded, 46 generated, 17 goal tests |
| Baseline A\*, our Manhattan (the notebook one is not admissible) | 17 expanded |
| Exhaustive 8-Puzzle check | 181,440 boards, 0 violations, Linear Conflict larger on 44.1% |
| Tier 1, A\*, boards solved with both heuristics | 15-Puzzle (26 boards): 18,068 expanded with Manhattan, 7,500 with Linear Conflict. 8-Puzzle (40 boards): 24,274 and 13,828 |
| IDA\* solved boards | 72 of 72 |

Runtimes depend on the machine. The ratios between algorithms and heuristics should be similar, the absolute times will not be. The numbers in the findings cells of each notebook come from a macOS arm64 machine. Re-running replaces the logs and cell outputs on yours; the findings text is written by hand and does not update.

## Where the results are

```
notebooks/logs/tier1_linear_conflict/    boards.json, runs.csv, linear_conflict_vs_manhattan.png, experiment_log.json
notebooks/logs/ida_vs_rbfs/              runs.csv, ida_vs_rbfs.png, experiment_log.json
notebooks/logs/*.txt                     plain-text copy of each experiment log
```

Every notebook records the Python version, operating system, current commit, whether `f104e03` is an ancestor of it, and whether `aima/` differs from it.

## Known limitations

- Each run is stopped after a node budget (5,000 expansions for A\*, 200,000 for IDA\* and RBFS), because the repository's searches have no limit of their own. Runs that hit it are counted as unsolved and left out of the paired comparisons.
- Boards are random walks from the goal, so their optimal solutions are short (up to 36 moves for the 15-Puzzle). These are not hard 15-Puzzle instances.
- Peak memory is the peak of traced Python allocations during one search per configuration, not process memory.
- No significance tests are reported; ratios, counts of boards where one arm is better and totals are given instead.
- Heuristics are pure Python, so their per-call cost is higher than in compiled code.

## Attribution

Base repository: https://github.com/aimacode/aima-python, MIT licence (see `LICENSE`), commit `f104e03`. Code by Peter Norvig and contributors. Additions in `extensions/` and the notebooks listed above are ours.
