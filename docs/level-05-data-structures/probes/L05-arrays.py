"""Referential storage versus compact storage, measured."""

import array
import sys
import time
import tracemalloc

print("== a list holds references, and repetition shows it")
counters = [0] * 8
print("ids of the eight cells:", len({id(c) for c in counters}), "distinct object(s)")
counters[2] += 1
print("after counters[2] += 1:", counters[:4], "| cell 2 is a new object:",
      id(counters[2]) != id(counters[0]), "| others untouched:",
      len({id(c) for c in counters[:2] + counters[3:]}) == 1)

names = ["Rene", "Joseph", "Janet"]
names_copy = list(names)
print("a copied list shares its elements:", names_copy[0] is names[0])

print("\n== the same values, stored compactly")
compact = array.array("q", [10, 20, 30])
print("array:", compact, "| itemsize:", compact.itemsize, "| len:", len(compact),
      "| getsizeof:", sys.getsizeof(compact))
print("memoryview of it:", memoryview(compact).tolist())
a, b = compact[0], compact[0]
print("two reads of cell 0 are distinct objects:", a is b, "(boxed on access)")

print("\n== one million 64-bit integers, three ways")
n = 1_000_000
for label, build in (
    ("list of ints", lambda: list(range(n))),
    ("array('q')", lambda: array.array("q", range(n))),
    ("bytearray", lambda: bytearray(8 * n)),
):
    tracemalloc.start()
    t0 = time.perf_counter()
    data = build()
    elapsed = time.perf_counter() - t0
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    print(f"{label:14}: build {elapsed*1e3:7.2f} ms | peak {peak/1e6:7.2f} MB | getsizeof {sys.getsizeof(data)/1e6:6.2f} MB")
    del data

print("\n== compact is smaller, not automatically faster")
data_list = list(range(1_000_000))
data_array = array.array("q", range(1_000_000))
for label, data in (("list", data_list), ("array", data_array)):
    best = min(
        (lambda t0=time.perf_counter(): (sum(data), time.perf_counter() - t0)[1])()
        for _ in range(3)
    )
    print(f"sum over {label:5}: {best*1e3:7.2f} ms (total {sum(data)})")

print("\n== strings are compact, and the width depends on the text (PEP 393)")
for text, label in (("a" * 1000, "latin-1"), ("€" * 1000, "2-byte"), ("𝄞" * 1000, "4-byte")):
    print(f"{label:8}: {len(text)} chars, {sys.getsizeof(text)} bytes, "
          f"{sys.getsizeof(text)/max(len(text),1):.2f} bytes per char")

print("\n== a two-dimensional array is offset arithmetic on one block")
rows, cols = 3, 4
flat = array.array("i", range(rows * cols))
def at(r, c):
    return flat[r * cols + c]
print("flat[r*cols + c]:", [[at(r, c) for c in range(cols)] for r in range(rows)])
nested = [[r * cols + c for c in range(cols)] for r in range(rows)]
print("list of lists agrees:", nested == [[at(r, c) for c in range(cols)] for r in range(rows)])
print(f"getsizeof flat: {sys.getsizeof(flat)} | nested: {sys.getsizeof(nested) + sum(sys.getsizeof(row) for row in nested)}")

print("\n== compact arrays have fixed-width cells, lists do not")
small = array.array("b", [127])
try:
    small.append(128)
except OverflowError as e:
    print("array('b').append(128) ->", type(e).__name__, e)
big = [10 ** 30]
print("a list element may grow without limit:", big[0], "| its size:", sys.getsizeof(big[0]), "bytes")

print("\n== building compactly: frombytes beats appending")
blob = array.array("q", range(200_000)).tobytes()
t0 = time.perf_counter()
appended = array.array("q")
for k in range(200_000):
    appended.append(k)
append_time = time.perf_counter() - t0
t0 = time.perf_counter()
from_bytes = array.array("q")
from_bytes.frombytes(blob)
bytes_time = time.perf_counter() - t0
print(f"append loop: {append_time*1e3:8.2f} ms | frombytes: {bytes_time*1e3:8.2f} ms | {append_time/bytes_time:.0f}x")
print("same contents:", appended == from_bytes)
