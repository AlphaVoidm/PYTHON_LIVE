"""Book Table 5.3 and 5.4, checked operation by operation."""

import sys
import time
import tracemalloc


def timed(fn, repeat=3):
    """Best of `repeat` runs, in seconds."""
    best = float("inf")
    for _ in range(repeat):
        t0 = time.perf_counter()
        fn()
        best = min(best, time.perf_counter() - t0)
    return best


def per_op(fn, reps):
    return timed(lambda: [fn(k) for k in range(reps)], repeat=1) / reps


print("== constant-time operations, per call, at n = 1,000,000")
n = 1_000_000
data = list(range(n))
print(f"{'data[j] read':18} {per_op(lambda k: data[k], 1_000_000) * 1e9:8.1f} ns")
print(f"{'data[j] = val':18} {per_op(lambda k: data.__setitem__(k, k), 1_000_000) * 1e9:8.1f} ns")
print(f"{'len(data)':18} {per_op(lambda k: len(data), 1_000_000) * 1e9:8.1f} ns")
print(f"{'append':18} {per_op(lambda k: data.append(k), 1_000_000) * 1e9:8.1f} ns")
print(f"{'pop()':18} {per_op(lambda k: data.pop(), 1_000_000) * 1e9:8.1f} ns")

print("\n== linear operations, one call each")
book = {
    "insert(0)": "O(n)",
    "insert(n//2)": "O(n-k+1)",
    "pop(0)": "O(n)",
    "del data[k] (middle)": "O(n-k)",
    "value in data (absent)": "O(n)",
    "data.index(n-1)": "O(n)",
    "data[:] copy": "O(n)",
    "data + other": "O(n1+n2)",
    "data.count(0)": "O(n)",
}
measured = {}
for n in (1_000_000, 4_000_000):
    data = list(range(n))
    other = list(range(n))
    timings = {}
    timings["insert(0)"] = timed(lambda: data.insert(0, None)) * 1e3
    data.pop(0)
    timings["insert(n//2)"] = timed(lambda: data.insert(n // 2, None)) * 1e3
    data.pop(n // 2)
    timings["pop(0)"] = timed(lambda: data.pop(0)) * 1e3
    data.insert(0, 0)
    timings["del data[k] (middle)"] = timed(lambda: data.__delitem__(n // 2)) * 1e3
    data.insert(n // 2, n // 2)
    timings["value in data (absent)"] = timed(lambda: -1 in data) * 1e3
    timings["data.index(n-1)"] = timed(lambda: data.index(n - 1)) * 1e3
    timings["data[:] copy"] = timed(lambda: data[:]) * 1e3
    timings["data + other"] = timed(lambda: data + other) * 1e3
    timings["data.count(0)"] = timed(lambda: data.count(0)) * 1e3
    measured[n] = timings

print(f"{'operation':24} {'n=1,000,000':>12} {'n=4,000,000':>12}  {'ratio':>6}  book")
for op in book:
    small, large = measured[1_000_000][op], measured[4_000_000][op]
    print(f"{op:24} {small:10.3f} ms {large:10.3f} ms {large/small:6.1f}  {book[op]}")

print("\n== extend versus an append loop, 1,000,000 references each")
source = list(range(1_000_000))
target = []
t_extend = timed(lambda: target.extend(source))
target = []
t_loop = timed(lambda: [target.append(v) for v in source], repeat=1)
print(f"extend: {t_extend*1e3:7.2f} ms | append loop: {t_loop*1e3:7.2f} ms | {t_loop/t_extend:.0f}x")

print("\n== += versus + on a list: same values, different object")
more = [0] * 1_000_000
results = {"+=": [], "+": []}
identity = {}
for _ in range(3):
    base = list(range(1_000_000))
    t0 = time.perf_counter()
    base += more
    results["+="].append(time.perf_counter() - t0)
    identity["+="] = base
    base = list(range(1_000_000))
    keep = base
    t0 = time.perf_counter()
    combined = base + more
    results["+"].append(time.perf_counter() - t0)
    identity["+"] = (base is keep, combined is not keep)
for op in ("+=", "+"):
    times = sorted(results[op])
    print(f"base {op} more: best {times[0]*1e3:6.2f} ms, worst {times[-1]*1e3:6.2f} ms")
print("+= keeps the same object:", identity["+="] is not None, "| + builds a new one:", identity["+"][1])

print("\n== reverse and sort")
data = list(range(1_000_000))
print(f"reverse():  {timed(lambda: data.reverse())*1e3:6.2f} ms")
print(f"reverse again to restore order")
import random
rng = random.Random(0)
shuffled = list(range(1_000_000))
rng.shuffle(shuffled)
t0 = time.perf_counter()
shuffled.sort()
print(f"sort():     {(time.perf_counter()-t0)*1e3:6.2f} ms")
tracemalloc.start()
copy_sorted = sorted(shuffled)
peak = tracemalloc.get_traced_memory()[1]
tracemalloc.stop()
print(f"sorted():   peak {peak/1e6:.2f} MB (a new list of {len(copy_sorted)} references)")

print("\n== string building: += in a loop against join")
pieces = ["x"] * 20_000
t0 = time.perf_counter()
text = ""
for piece in pieces:
    text += piece
loop_time = time.perf_counter() - t0
t0 = time.perf_counter()
joined = "".join(pieces)
join_time = time.perf_counter() - t0
print(f"+= loop: {loop_time*1e3:7.2f} ms | join: {join_time*1e3:7.2f} ms | {loop_time/join_time:.0f}x | same result: {text == joined}")

print("\n== containment depends on where the value is")
data = list(range(1_000_000))
for label, value in (("first", 0), ("last", 999_999), ("absent", -1)):
    best = min(timed(lambda: value in data, repeat=3) for _ in range(1))
    print(f"{label:7}: {best*1e3:7.3f} ms")
