"""Measure growth, fit the exponent, and find where an asymptotically worse choice wins."""

import math
import time
from bisect import bisect_left

# --------------------------------------------------------------- timing rig
def best_of(fn, *args, repeat=5):
    """Smallest of `repeat` runs: the minimum is the least noisy estimate."""
    best = math.inf
    for _ in range(repeat):
        t0 = time.perf_counter()
        fn(*args)
        best = min(best, time.perf_counter() - t0)
    return best


def slope(fn, sizes, repeat=5):
    """Least-squares slope of log(time) against log(n): the measured exponent."""
    xs, ys = [], []
    for n in sizes:
        arg = list(range(n))
        t = best_of(fn, arg, repeat=repeat)
        xs.append(math.log(n))
        ys.append(math.log(t))
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = sum((x - mx) ** 2 for x in xs)
    return num / den


# --------------------------------------------------------------- the workloads
def find_max(data):
    biggest = data[0]
    for value in data[1:]:
        if value > biggest:
            biggest = value
    return biggest


def has_duplicates_naive(data):
    for i in range(len(data)):
        for j in range(i + 1, len(data)):
            if data[i] == data[j]:
                return True
    return False


def has_duplicates_set(data):
    seen = set()
    for value in data:
        if value in seen:
            return True
        seen.add(value)
    return False


def binary_search(data, target=None):
    data = sorted(data)
    lo, hi = 0, len(data)
    while lo < hi:
        mid = (lo + hi) // 2
        if data[mid] < target:
            lo = mid + 1
        else:
            hi = mid
    return lo


sizes = [200, 400, 800, 1600, 3200]

print("== measured exponents (log-log slope of time against n)")
print(f"find_max            O(n)      measured {slope(find_max, sizes):.2f}")
print(f"has_duplicates_set  O(n)      measured {slope(has_duplicates_set, sizes):.2f}")
print(f"has_duplicates_naive O(n^2)   measured {slope(has_duplicates_naive, [50, 100, 200, 400, 800]):.2f}")
print(f"sorted()            O(n log n) measured {slope(sorted, sizes):.2f}")

print("\n== doubling ratios separate n from n log n where a slope cannot")
import random
rng = random.Random(0)
prev_find = prev_sort = None
for k in (13, 14, 15, 16):
    n = 2 ** k
    data = [rng.random() for _ in range(n)]
    t_find = best_of(find_max, data, repeat=3)
    t_sort = best_of(sorted, data, repeat=3)
    ratio_find = "" if prev_find is None else f"{t_find/prev_find:5.2f}"
    ratio_sort = "" if prev_sort is None else f"{t_sort/prev_sort:5.2f}"
    predicted = "" if prev_sort is None else f"{2 + 2/math.log2(n):5.2f}"
    print(f"n=2^{k}: find_max {t_find*1e3:7.3f} ms (x{ratio_find}) | "
          f"sorted {t_sort*1e3:7.3f} ms (x{ratio_sort}) | n log n predicts x{predicted}")
    prev_find, prev_sort = t_find, t_sort

print("\n== one fixed operation, five runs: how noisy is a clock?")
data = list(range(100_000))
runs = []
for _ in range(5):
    t0 = time.perf_counter()
    find_max(data)
    runs.append(time.perf_counter() - t0)
print("runs (ms):", " ".join(f"{r*1e3:.2f}" for r in runs))
print(f"spread: {max(runs)/min(runs):.2f}x between slowest and fastest")

print("\n== clock resolution")
t0 = time.perf_counter()
x = 1 + 1
smallest = time.perf_counter() - t0
print(f"a single addition measured as {smallest*1e9:.0f} ns; perf_counter resolution is about {time.get_clock_info('perf_counter').resolution*1e9:.0f} ns")

print("\n== the crossover: building a set costs more than it saves, until it does")
data = list(range(5000))
for n in (5, 20, 100, 500, 2000, 5000):
    chunk = data[:n]
    lookup_list = []
    lookup_set = []
    for _ in range(20):
        t0 = time.perf_counter()
        for value in chunk:
            value in chunk
        lookup_list.append(time.perf_counter() - t0)
        t0 = time.perf_counter()
        prepared = set(chunk)
        for value in chunk:
            value in prepared
        lookup_set.append(time.perf_counter() - t0)
    print(f"n={n:5}: list scan {min(lookup_list)*1e6:8.1f} us | set looked-up {min(lookup_set)*1e6:8.1f} us")

print("\n== same big-O, different constant")
def sum_loop(data):
    total = 0
    for value in data:
        total += value
    return total

def sum_builtin(data):
    return sum(data)

for n in (100_000, 400_000):
    data = list(range(n))
    a, b = best_of(sum_loop, data), best_of(sum_builtin, data)
    print(f"n={n:7}: python loop {a*1e3:7.2f} ms | builtin sum {b*1e3:7.2f} ms | ratio {a/b:.0f}x")

print("\n== summations and logarithms, checked numerically")
n = 100_000
harmonic = sum(1 / k for k in range(1, n + 1))
print(f"H_{n} = {harmonic:.6f} | ln n + gamma = {math.log(n) + 0.5772156649:.6f}")
print(f"sum of 1..{n} = {n*(n+1)//2} | loop agrees: {sum(range(1, n+1)) == n*(n+1)//2}")
print(f"log2(1024) = {math.log2(1024):.1f} | ln(1024)/ln(2) = {math.log(1024)/math.log(2):.1f}")
print(f"levels in a binary tree of {n} leaves: {math.ceil(math.log2(n))}")
