"""Two-dimensional data: construction mistakes, storage costs, and traversal order."""

import array
import sys
import time
import tracemalloc


def timed(fn, repeat=3):
    best = float("inf")
    for _ in range(repeat):
        t0 = time.perf_counter()
        fn()
        best = min(best, time.perf_counter() - t0)
    return best


print("== three ways to write the same 3x6 table")
rows, cols = 3, 6

flat_multiplied = [0] * (rows * cols)
print("A. [0] * (r*c) gives a single list of length", len(flat_multiplied), "- not a table")

aliased = [[0] * cols] * rows
aliased[2][0] = 100
print("B. [[0]*c] * r: setting data[2][0] = 100 gives", aliased)
print("   every row is the same object:", aliased[0] is aliased[1], "|", aliased[1] is aliased[2])

correct = [[0] * cols for _ in range(rows)]
correct[2][0] = 100
print("C. [[0]*c for _ in range(r)]: setting data[2][0] = 100 gives", correct)
print("   rows are distinct objects:", len({id(row) for row in correct}), "distinct rows")

print("\n== the same bug at scale: one write, a thousand rows changed")
n = 1000
bad = [[0] * n] * n
bad[0][0] = 1
print("rows changed by one write:", sum(1 for row in bad if row[0] == 1), "of", n)
good = [[0] * n for _ in range(n)]
good[0][0] = 1
print("rows changed by one write:", sum(1 for row in good if row[0] == 1), "of", n)

print("\n== what a 1000x1000 integer table costs, four representations")
n = 1000
representations = {
    "list of lists (zeros)": lambda: [[0] * n for _ in range(n)],
    "list of lists (distinct ints)": lambda: [list(range(n)) for _ in range(n)],
    "flat list": lambda: list(range(n * n)),
    "flat array('q')": lambda: array.array("q", range(n * n)),
}
for label, build in representations.items():
    tracemalloc.start()
    t0 = time.perf_counter()
    table = build()
    elapsed = time.perf_counter() - t0
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    shallow = sys.getsizeof(table)
    print(f"{label:30} build {elapsed*1e3:7.1f} ms | peak {peak/1e6:7.2f} MB | getsizeof {shallow/1e6:6.2f} MB")
    del table

print("\n== traversal order matters more than representation")
n = 800
nested = [[k * n + j for j in range(n)] for k in range(n)]
flat = array.array("q", range(n * n))


def row_major_nested():
    total = 0
    for i in range(n):
        row = nested[i]
        for j in range(n):
            total += row[j]
    return total


def column_major_nested():
    total = 0
    for j in range(n):
        for i in range(n):
            total += nested[i][j]
    return total


def row_major_flat():
    total = 0
    base = 0
    for i in range(n):
        for j in range(n):
            total += flat[base + j]
        base += n
    return total


def column_major_flat():
    total = 0
    for j in range(n):
        for i in range(n):
            total += flat[i * n + j]
    return total


results = {
    "nested, row-major": timed(row_major_nested, repeat=1),
    "nested, column-major": timed(column_major_nested, repeat=1),
    "flat, row-major": timed(row_major_flat, repeat=1),
    "flat, column-major": timed(column_major_flat, repeat=1),
}
fastest = min(results.values())
for label, seconds in results.items():
    print(f"{label:24} {seconds*1e3:8.1f} ms  ({seconds/fastest:4.1f}x the fastest)")

print("\n== transposing: zip builds tuples, and the rows are still shared references")
small = [[i * 4 + j for j in range(4)] for i in range(3)]
transposed = list(zip(*small))
print("3x4 becomes", len(transposed), "rows of", len(transposed[0]), "| first row:", transposed[0])
print("cell types after zip:", type(transposed[0]).__name__, "(tuples, not lists)")

print("\n== indexing cost: two lookups against one multiply-and-add")
n = 1000
nested = [[j for j in range(n)] for _ in range(n)]
flat = list(range(n * n))
print(f"nested[i][j]: {timed(lambda: [nested[i][n - 1] for i in range(n)], repeat=1)*1e6:8.1f} us for {n} rows")
print(f"flat[i*n + j]: {timed(lambda: [flat[i * n + (n - 1)] for i in range(n)], repeat=1)*1e6:8.1f} us for {n} rows")
