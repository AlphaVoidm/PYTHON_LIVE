"""L06 L01 — how these two books argue, and what each kind of claim costs to check.

Three experiments, one per claim the two books open with:

  A  TADM 1.1: the robot tour. Nearest-neighbour and closest-pair are the two
     heuristics the book breaks on its own instances (Figures 1.2-1.4). Brute
     force gives the optimum for six points, so "reasonable-looking" becomes a
     measured failure rate rather than an anecdote.

  B  TADM 1.2: movie scheduling. Three greedy rules, one of which the book
     proves optimal (earliest completion date), two of which it breaks. Counting
     failures and the worst ratio over random interval sets prices the book's
     "algorithm correctness must be demonstrated".

  C  CLRS 1.2: the faster computer. The book pits a 1000x faster machine running
     insertion sort against a slow one running merge sort, on 10 million numbers.
     Measure both algorithms' actual constants here, then ask what the book's
     arithmetic predicts and what this machine would take.

Run:  python3 docs/level-06-algorithms/probes/L06-L01-two-arguments.py
"""

from __future__ import annotations

import itertools
import math
import random
import statistics
import time

Point = tuple[float, float]


# --------------------------------------------------------------------- A: robot tour
def tour_length(points: list[Point], order: list[int]) -> float:
    return sum(
        math.dist(points[order[i]], points[order[(i + 1) % len(order)]])
        for i in range(len(order))
    )


def nearest_neighbor(points: list[Point], start: int = 0) -> list[int]:
    """TADM's NearestNeighbor(P): repeatedly visit the closest unvisited point."""
    n = len(points)
    unvisited = set(range(n)) - {start}
    order = [start]
    while unvisited:
        here = points[order[-1]]
        nxt = min(unvisited, key=lambda j: (math.dist(here, points[j]), j))
        order.append(nxt)
        unvisited.remove(nxt)
    return order


def closest_pair(points: list[Point], start: int = 0) -> list[int]:
    """TADM's ClosestPair(P): take the globally closest unused pair, each as a path end."""
    n = len(points)
    pairs = sorted(
        ((math.dist(points[i], points[j]), i, j) for i, j in itertools.combinations(range(n), 2))
    )
    used: list[int] = []
    ends: set[int] = set()
    for _, i, j in pairs:
        if len(used) == n:
            break
        if i not in ends and j not in ends:
            used += [i, j]
            ends |= {i, j}
    if len(used) < n:
        used += [v for v in range(n) if v not in ends]
    return used


def optimal_tour(points: list[Point]) -> tuple[float, list[int]]:
    """Brute force: n! orderings, cheapest found. Fixed start to cut the symmetry."""
    n = len(points)
    best, best_order = math.inf, []
    for rest in itertools.permutations(range(1, n)):
        order = [0, *rest]
        length = tour_length(points, order)
        if length < best:
            best, best_order = length, order
    return best, best_order


# Figure 1.3's points, read off the numbers printed in the book: 3 -5 11 -1 1 0 -21 -1 0 1 3 11.
BAD_INSTANCE: list[Point] = [(3, -5), (11, -1), (1, 0), (-21, -1), (0, 1), (3, 11)]
# Figure 1.2 is a picture, not coordinates. This is a synthetic stand-in for what it
# shows — points in convex position, where nearest-neighbour has nothing to get wrong.
RING_INSTANCE: list[Point] = [
    (0.0, 0.0), (10.0, 0.0), (11.0, 5.0), (8.0, 10.0), (2.0, 10.0), (-1.0, 5.0),
]


def experiment_a() -> None:
    print("A. TADM 1.1 — the robot tour")
    for name, pts in (
        ("Figure 1.3 (book's coordinates)", BAD_INSTANCE),
        ("convex ring (synthetic stand-in for Figure 1.2)", RING_INSTANCE),
    ):
        optimum, order = optimal_tour(pts)
        nn = tour_length(pts, nearest_neighbor(pts))
        cp = tour_length(pts, closest_pair(pts))
        print(f"   {name}: optimal {optimum:8.2f}  nearest-neighbour {nn:8.2f} ({nn / optimum:5.2f}x)"
              f"  closest-pair {cp:8.2f} ({cp / optimum:5.2f}x)")
        print(f"      optimal order: {order}")

    rng = random.Random(20260102)
    n = 9
    trials = 60
    nn_ratios, cp_ratios = [], []
    nn_optimal = cp_optimal = 0
    for _ in range(trials):
        pts = [(rng.uniform(0, 100), rng.uniform(0, 100)) for _ in range(n)]
        optimum, _ = optimal_tour(pts)
        nn = tour_length(pts, nearest_neighbor(pts))
        cp = tour_length(pts, closest_pair(pts))
        nn_ratios.append(nn / optimum)
        cp_ratios.append(cp / optimum)
        nn_optimal += nn == optimum
        cp_optimal += cp == optimum
    print(f"   {trials} random instances, n={n} (optimal by brute force, {math.factorial(n - 1):,} tours each):")
    print(f"      nearest-neighbour: optimal {nn_optimal}/{trials}, median ratio "
          f"{statistics.median(nn_ratios):.3f}x, worst {max(nn_ratios):.3f}x")
    print(f"      closest-pair:      optimal {cp_optimal}/{trials}, median ratio "
          f"{statistics.median(cp_ratios):.3f}x, worst {max(cp_ratios):.3f}x")


# --------------------------------------------------------------- B: movie scheduling
Interval = tuple[int, int]


def earliest_completion(jobs: list[Interval]) -> list[Interval]:
    """OptimalScheduling: accept the job that finishes first, drop what overlaps it."""
    remaining = sorted(jobs, key=lambda j: j[1])
    taken: list[Interval] = []
    for job in remaining:
        if all(job[1] <= t[0] or job[0] >= t[1] for t in taken):
            taken.append(job)
    return taken


def earliest_start(jobs: list[Interval]) -> list[Interval]:
    taken: list[Interval] = []
    for job in sorted(jobs):
        if all(job[1] <= t[0] or job[0] >= t[1] for t in taken):
            taken.append(job)
    return taken


def shortest_first(jobs: list[Interval]) -> list[Interval]:
    """ShortestJobFirst: accept the shortest job, delete every interval it hits."""
    pool = list(jobs)
    taken: list[Interval] = []
    while pool:
        job = min(pool, key=lambda j: j[1] - j[0])
        taken.append(job)
        pool = [j for j in pool if j[1] <= job[0] or j[0] >= job[1]]
    return taken


def optimal_schedule(jobs: list[Interval]) -> list[Interval]:
    """Brute force over subsets: the largest set of pairwise disjoint intervals."""
    best: list[Interval] = []
    for size in range(len(jobs), 0, -1):
        for combo in itertools.combinations(jobs, size):
            ordered = sorted(combo)
            if all(ordered[i][1] <= ordered[i + 1][0] for i in range(len(ordered) - 1)):
                return list(combo)
        if best:
            break
    return best


def experiment_b() -> None:
    print("\nB. TADM 1.2 — selecting the right jobs (intervals, equal pay)")
    rng = random.Random(20260102)
    trials = 300
    failures = {"earliest-start": 0, "shortest-first": 0, "earliest-completion": 0}
    worst = {"earliest-start": 1.0, "shortest-first": 1.0, "earliest-completion": 1.0}
    for _ in range(trials):
        jobs = []
        for _ in range(8):
            start = rng.randrange(0, 30)
            jobs.append((start, start + rng.randrange(1, 8)))
        jobs = list(dict.fromkeys(jobs))
        optimum = len(optimal_schedule(jobs))
        for name, rule in (
            ("earliest-start", earliest_start),
            ("shortest-first", shortest_first),
            ("earliest-completion", earliest_completion),
        ):
            got = len(rule(jobs))
            if got != optimum:
                failures[name] += 1
                worst[name] = min(worst[name], got / optimum)
    for name in failures:
        print(f"   {name:20s} suboptimal on {failures[name]:3d}/{trials} instances, "
              f"worst ratio {worst[name]:.3f} of optimal")
    print("   the book's claim: shortest-first can be limited to half the optimal payoff")


# --------------------------------------------------------- C: the faster computer
def insertion_sort(a: list[int]) -> list[int]:
    s = list(a)
    for i in range(1, len(s)):
        key = s[i]
        j = i - 1
        while j >= 0 and s[j] > key:
            s[j + 1] = s[j]
            j -= 1
        s[j + 1] = key
    return s


def merge_sort(a: list[int]) -> list[int]:
    if len(a) <= 1:
        return list(a)
    mid = len(a) // 2
    left, right = merge_sort(a[:mid]), merge_sort(a[mid:])
    out: list[int] = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            out.append(left[i])
            i += 1
        else:
            out.append(right[j])
            j += 1
    out += left[i:]
    out += right[j:]
    return out


def best_time(fn, data, repeats: int = 3) -> float:
    best = math.inf
    for _ in range(repeats):
        start = time.perf_counter()
        fn(data)
        best = min(best, time.perf_counter() - start)
    return best


def experiment_c() -> None:
    print("\nC. CLRS 1.2 — a faster computer running the worse algorithm")
    rng = random.Random(20260102)
    rows = []
    for n in (250, 500, 1000, 2000):
        data = [rng.randrange(n) for _ in range(n)]
        ins = best_time(insertion_sort, data)
        ms = best_time(merge_sort, data)
        rows.append((n, ins, ms))
        print(f"   n={n:5d}: insertion {ins * 1e3:8.2f} ms   merge {ms * 1e3:7.2f} ms   "
              f"ratio {ins / ms:6.2f}x")
    # Fit each curve: insertion ~ c1 n^2, merge ~ c2 n log2 n.
    c1 = statistics.mean(t / (n * n) for n, t, _ in rows)
    c2 = statistics.mean(t / (n * math.log2(n)) for n, _, t in rows)
    print(f"   fitted constants on this machine: insertion {c1:.3e} s/op^2, "
          f"merge {c2:.3e} s/(op*log2 op)")

    # Does the fit predict a size it was not fitted on?
    check_n = 8000
    data = [rng.randrange(check_n) for _ in range(check_n)]
    measured = best_time(insertion_sort, data, repeats=2)
    predicted = c1 * check_n * check_n
    print(f"   fit check at n={check_n}: insertion measured {measured:.3f} s, "
          f"fit predicts {predicted:.3f} s ({predicted / measured:.2f}x off)")

    n = 10_000_000
    ins_here = c1 * n * n
    ms_here = c2 * n * math.log2(n)
    print(f"   extrapolated to n=10,000,000 (CLRS's array size): insertion {ins_here / 3600:9.1f} h, "
          f"merge {ms_here / 60:8.1f} min on this machine")

    # CLRS's setup, replayed with measured constants instead of assumed instruction
    # counts: machine A is 1000x faster than B, and runs the quadratic sort.
    fast = 1000.0
    a_time = ins_here / fast
    b_time = ms_here
    print(f"   CLRS's experiment replayed: A (1000x faster) runs insertion sort in "
          f"{a_time / 60:7.2f} min, B runs merge sort in {b_time / 60:7.2f} min "
          f"-> B wins by {a_time / b_time:5.1f}x")

    # CLRS's own accounting: insertion 2n^2 instructions, merge 50 n log2 n,
    # A at 10^10 instructions/s, B at 10^7 instructions/s.
    ins_book = 2 * n * n / 1e10
    ms_book = 50 * n * math.log2(n) / 1e7
    print(f"   CLRS's own arithmetic: A {ins_book / 3600:9.2f} h, B {ms_book / 60:8.2f} min, "
          f"B faster by {ins_book / ms_book:6.2f}x")


if __name__ == "__main__":
    experiment_a()
    experiment_b()
    experiment_c()
