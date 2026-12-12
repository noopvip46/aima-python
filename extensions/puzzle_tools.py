"""Helpers for the sliding-puzzle experiments (P1: Search and Heuristics).

Everything that is an algorithm or a puzzle comes from the repository (aima.search):
    astar_search, iterative_deepening_astar_search, recursive_best_first_search,
    EightPuzzle, NPuzzle, InstrumentedProblem, and aima.utils.manhattan_distance.

This module adds only what the repository does not have:
    * manhattan / linear_conflict heuristics that work for any board size
      (the repository ships Hamming for NPuzzle, and a 3x3-only Manhattan inside search.ipynb)
    * seeded benchmark boards
    * a node budget, so that a hopeless run stops instead of running forever
    * timing through IPython's %timeit (the tool search.ipynb uses) and peak memory through tracemalloc,
      both on the plain, uninstrumented problem
"""

import csv
import gc
import math
import os
import random
import time
import tracemalloc

from aima.search import EightPuzzle, InstrumentedProblem, NPuzzle
from aima.utils import manhattan_distance


# ---- heuristics -------------------------------------------------------------------------------------

def goal_tuple(n):
    return tuple(range(1, n * n)) + (0,)


def make_heuristics(n):
    """Return (manhattan, linear_conflict) for the n x n puzzle with the standard goal 1..n^2-1, blank last.
    Both take a search Node, like the heuristics the repository's search functions expect."""
    goal = goal_tuple(n)
    goal_pos = {tile: divmod(i, n) for i, tile in enumerate(goal)}
    cells = [divmod(i, n) for i in range(n * n)]

    def manhattan(node):
        """Sum over tiles 1..n^2-1 of the Manhattan distance to the goal cell (the blank is not counted)."""
        total = 0
        for i, tile in enumerate(node.state):
            if tile:
                total += manhattan_distance(cells[i], goal_pos[tile])
        return total

    def _lis(seq):
        """Length of the longest increasing subsequence (sequences here have at most n items)."""
        best = []
        for x in seq:
            best.append(1 + max((best[j] for j in range(len(best)) if seq[j] < x), default=0))
        return max(best, default=0)

    def linear_conflict(node):
        """Manhattan + 2 for every tile that must leave its goal row/column to let the others pass.

        Two tiles conflict when both are in their goal row (or column) but in the reverse order.
        In a line with k such tiles, at least k - LIS(goal positions in current order) of them must step out,
        and each needs two extra moves (out and back). Rows and columns are independent, so the terms add up.
        """
        state = node.state
        total = manhattan(node)
        for r in range(n):                                  # rows
            line = [goal_pos[state[r * n + c]][1] for c in range(n)
                    if state[r * n + c] and goal_pos[state[r * n + c]][0] == r]
            total += 2 * (len(line) - _lis(line))
        for c in range(n):                                  # columns
            line = [goal_pos[state[r * n + c]][0] for r in range(n)
                    if state[r * n + c] and goal_pos[state[r * n + c]][1] == c]
            total += 2 * (len(line) - _lis(line))
        return total

    return manhattan, linear_conflict


# ---- problems and benchmark boards ----------------------------------------------------------------------

def new_problem(n, state):
    """The repository's EightPuzzle for 3x3, its NPuzzle for everything else (4 = the 15-puzzle)."""
    if n == 3:
        return EightPuzzle(tuple(state))
    return NPuzzle(initial=tuple(state), size=n, shuffle=0)


def make_benchmark(n, walk_lengths, per_length, seed):
    """Seeded boards: random walks away from the goal using the repository's own actions/result.
    A walk of length L gives a board whose optimal solution is at most L moves.
    No immediate undo moves, goal and duplicate boards are skipped."""
    rng = random.Random(f"{seed}-{n}")
    problem = new_problem(n, goal_tuple(n))
    opposite = {"UP": "DOWN", "DOWN": "UP", "LEFT": "RIGHT", "RIGHT": "LEFT"}
    seen = {goal_tuple(n)}
    boards = []
    for L in walk_lengths:
        k = attempts = 0
        while k < per_length:
            attempts += 1
            if attempts > 200 * per_length:
                raise ValueError(f"cannot find {per_length} distinct boards with a walk of {L} moves")
            state, last = goal_tuple(n), None
            for _ in range(L):
                moves = [a for a in problem.actions(state) if a != opposite.get(last)]
                last = rng.choice(moves)
                state = problem.result(state, last)
            if state in seen:
                continue
            seen.add(state)
            k += 1
            boards.append({"id": f"n{n}-w{L}-{k:02d}", "n": n, "walk": L, "state": list(state)})
    return boards


# ---- counting with a budget -------------------------------------------------------------------------------

class BudgetExceeded(Exception):
    pass


class BudgetedProblem(InstrumentedProblem):
    """The repository's InstrumentedProblem (counts expanded nodes in .succs, generated states in .states,
    goal tests in .goal_tests) plus a limit: after `max_expansions` expansions the run is abandoned."""

    def __init__(self, problem, max_expansions):
        super().__init__(problem)
        self.max_expansions = max_expansions

    def actions(self, state):
        if self.succs >= self.max_expansions:
            raise BudgetExceeded
        return super().actions(state)


def count_run(n, state, algorithm, h, budget):
    """Run one repository search once on one board and report what it did.
    status: solved / budget (too many expansions) / recursion (Python recursion limit hit)."""
    problem = BudgetedProblem(new_problem(n, state), budget)
    status, node = "solved", None
    try:
        node = algorithm(problem, h)
        if node is None:
            status = "no solution"
    except BudgetExceeded:
        status = "budget"
    except RecursionError:
        status = "recursion"
    return {"status": status, "cost": node.path_cost if node is not None else "",
            "expanded": problem.succs, "generated": problem.states, "goal_tests": problem.goal_tests}


# ---- timing with %timeit, memory with tracemalloc (both on the plain, uninstrumented problem) -------------------

REPEATS = 7


def timeit_run(n, state, algorithm, h, repeats=REPEATS):
    """Time one repository search on one board with IPython's %timeit: one search per repeat, `repeats`
    repeats, mean in seconds (the %timeit result's .average) and its standard deviation.
    The problem is built once outside the timed statement and is NOT wrapped in InstrumentedProblem."""
    from IPython import get_ipython
    ip = get_ipython()
    ip.user_ns.update(_t_problem=new_problem(n, state), _t_algorithm=algorithm, _t_h=h)
    result = ip.run_line_magic("timeit", f"-q -o -n 1 -r {repeats} _t_algorithm(_t_problem, _t_h)")
    return result.average, result.stdev


def peak_memory_kib(n, state, algorithm, h):
    """Peak Python memory allocated during one search, in KiB, measured with tracemalloc on the plain problem
    in a separate run (tracemalloc slows the search, so it is never combined with timing).
    Puzzle construction is outside the traced interval."""
    problem = new_problem(n, state)
    gc.collect()
    tracemalloc.start()
    try:
        algorithm(problem, h)
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    return peak / 1024


def timeit_call(fn, nodes, repeats=REPEATS):
    """%timeit a heuristic over a list of nodes. Returns mean microseconds per call."""
    from IPython import get_ipython
    ip = get_ipython()
    ip.user_ns.update(_t_fn=fn, _t_nodes=nodes)
    result = ip.run_line_magic("timeit", f"-q -o -r {repeats} [_t_fn(x) for x in _t_nodes]")
    return result.average / len(nodes) * 1e6


# ---- the experiment loop (resumable) ----------------------------------------------------------------------

FIELDS = ["problem", "board", "walk", "algorithm", "heuristic", "status", "cost", "expanded", "generated",
          "goal_tests", "time_mean_s", "time_std_s", "peak_kib"]


def run_suite(boards, algorithms, heuristics, budgets, out_csv, max_seconds=None):
    """For every board x algorithm x heuristic: count once on the instrumented problem (with a budget); if it solved,
    time it with %timeit (mean of 7) and measure its peak memory with tracemalloc, both on the plain problem.

    algorithms: {name: search function from aima.search}; heuristics: {n: {name: function}};
    budgets: {algorithm name: max expansions}. Rows are appended to out_csv, so an interrupted run resumes.
    Returns True when everything is done, False when stopped by max_seconds (env P1_MAX_SECONDS also works).
    """
    max_seconds = max_seconds if max_seconds is not None else float(os.environ.get("P1_MAX_SECONDS", "1e9"))
    done = set()
    new_file = not os.path.exists(out_csv)
    if not new_file:
        with open(out_csv) as f:
            for r in csv.DictReader(f):
                done.add((r["board"], r["algorithm"], r["heuristic"]))
    start = time.time()
    todo = [(b, a, h) for b in boards for a in algorithms for h in heuristics[b["n"]]
            if (b["id"], a, h) not in done]
    with open(out_csv, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if new_file:
            w.writeheader()
        for k, (b, a, h) in enumerate(todo):
            if time.time() - start > max_seconds:
                print(f"stopped after {len(done) + k} of {len(done) + len(todo)} runs")
                return False
            run = count_run(b["n"], b["state"], algorithms[a], heuristics[b["n"]][h], budgets[a])
            mean = std = peak = ""
            if run["status"] == "solved":
                mean, std = timeit_run(b["n"], b["state"], algorithms[a], heuristics[b["n"]][h])
                peak = peak_memory_kib(b["n"], b["state"], algorithms[a], heuristics[b["n"]][h])
            w.writerow({"problem": f"{b['n'] * b['n'] - 1}-puzzle", "board": b["id"], "walk": b["walk"],
                        "algorithm": a, "heuristic": h, **run,
                        "time_mean_s": mean, "time_std_s": std, "peak_kib": peak})
            f.flush()
    print(f"all {len(done) + len(todo)} runs done ({time.time() - start:.0f}s this session)")
    return True
