"""The book's list-growth experiment, re-run; then amortisation, counted and timed."""

import sys
import time

HEADER = sys.getsizeof([])


def capacity(seq):
    """Capacity in slots, inferred from the shallow size: (size - header) / 8."""
    return (sys.getsizeof(seq) - HEADER) // 8


print("== the book's experiment, re-run on this interpreter")
print("empty list:", sys.getsizeof([]), "bytes")
data = []
previous = capacity(data)
print(f"n=  0: {sys.getsizeof(data):4} bytes, capacity {previous}")
for n in range(1, 18):
    data.append(n)
    cap = capacity(data)
    if cap != previous:
        print(f"n={n:3}: {sys.getsizeof(data):4} bytes, capacity {cap:3}  <- grew")
        previous = cap

print("\n== the full growth pattern up to a million")
sizes = []
data = []
for n in range(1, 1_000_001):
    before = capacity(data)
    data.append(n)
    after = capacity(data)
    if after != before:
        sizes.append((n, after))
print("number of resizes:", len(sizes))
print("first ten (length, capacity):", sizes[:10])
print("last five:", sizes[-5:])
growth = [b / a for (n1, a), (n2, b) in zip(sizes, sizes[1:])]
print(f"capacity multiplier per resize: min {min(growth):.3f}, max {max(growth):.3f}")
print("final capacity minus length (slack slots):", capacity(data) - len(data))

print("\n== amortisation, counted: doubling versus growing by one")
def copies_doubling(n):
    capacity, copies = 1, 0
    for _ in range(n):
        if _ >= capacity:
            copies += capacity
            capacity *= 2
    return copies


def copies_increment(n):
    capacity, copies = 1, 0
    for k in range(n):
        if k >= capacity:
            copies += capacity
            capacity += 1
    return copies


for n in (1_000, 10_000, 50_000):
    d = copies_doubling(n)
    i = copies_increment(n)
    print(f"n={n:6}: doubling copies {d:9} ({d/n:.1f} per append) | "
          f"+1 copies {i:10} ({i/n:6.1f} per append)")

print("\n== a pure-Python dynamic array against list.append")
class DynamicArray:
    def __init__(self):
        self._data = [None] * 1
        self._n = 0

    def append(self, value):
        if self._n == len(self._data):
            self._resize(2 * len(self._data))
        self._data[self._n] = value
        self._n += 1

    def _resize(self, cap):
        old = self._data
        self._data = [None] * cap
        for k in range(self._n):
            self._data[k] = old[k]


n = 300_000
t0 = time.perf_counter()
mine = DynamicArray()
for k in range(n):
    mine.append(k)
mine_time = time.perf_counter() - t0
t0 = time.perf_counter()
builtin = []
for k in range(n):
    builtin.append(k)
builtin_time = time.perf_counter() - t0
print(f"{n} appends: pure Python {mine_time*1e3:8.2f} ms | list.append {builtin_time*1e3:8.2f} ms "
      f"| list is {mine_time/builtin_time:.0f}x faster")
print("same contents:", mine._data[:mine._n] == builtin)

print("\n== the worst single append is not amortised")
data = []
worst = 0.0
worst_at = 0
for k in range(1_000_000):
    t0 = time.perf_counter()
    data.append(k)
    dt = time.perf_counter() - t0
    if dt > worst:
        worst, worst_at = dt, k
print(f"slowest single append: {worst*1e6:.1f} us at n={worst_at} (a resize)")
t0 = time.perf_counter()
for k in range(1000):
    data.append(k)
print(f"average of the next 1000 appends: {(time.perf_counter()-t0)/1000*1e6:.3f} us")

print("\n== insert at the front is the other cost")
for n in (1_000, 10_000, 50_000):
    data = list(range(n))
    t0 = time.perf_counter()
    for k in range(1_000):
        data.insert(0, k)
    elapsed = time.perf_counter() - t0
    print(f"1000 front inserts into n={n:6}: {elapsed*1e3:7.2f} ms "
          f"({elapsed/1000*1e6:6.2f} us each)")
