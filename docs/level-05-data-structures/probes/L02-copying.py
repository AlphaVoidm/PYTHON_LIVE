"""Copying, slots and what a container of instances actually costs."""

import copy
import sys
import time
import tracemalloc

print("== shallow copy shares the elements")
warmtones = [["red"], ["orange"]]
palette = list(warmtones)
palette.append(["brown"])
palette[0].append("crimson")
print("warmtones:", warmtones, "| palette:", palette)
print("same outer object:", warmtones is palette, "| same inner object:", warmtones[0] is palette[0])

print("\n== deepcopy copies the graph, and keeps sharing inside it")
shared = ["red"]
graph = {"a": shared, "b": shared}
deep = copy.deepcopy(graph)
print("deep copy shares with the original:", deep["a"] is shared,
      "| but preserves sharing inside the copy:", deep["a"] is deep["b"])

cycle = {"name": "root"}
cycle["self"] = cycle
copy_cycle = copy.deepcopy(cycle)
print("cycle copied:", copy_cycle["self"] is copy_cycle,
      "| and is not the original:", copy_cycle is not cycle)

print("\n== the hooks a class can define")
class Box:
    def __init__(self, items):
        self.items = list(items)

    def __copy__(self):
        print("   __copy__ used", end=" ")
        return Box(self.items)

    def __deepcopy__(self, memo):
        print("   __deepcopy__ used", end=" ")
        return Box(copy.deepcopy(self.items, memo))

    def __repr__(self):
        return f"Box({self.items})"

b = Box([1, 2])
print("\ncopy.copy:", copy.copy(b), "| copy.deepcopy:", copy.deepcopy(b))

print("\n== what a copy costs")
n = 20_000
nested = [[k] for k in range(n)]
t0 = time.perf_counter()
for _ in range(10):
    list(nested)
shallow_time = (time.perf_counter() - t0) / 10
t0 = time.perf_counter()
copy.deepcopy(nested)
deep_time = time.perf_counter() - t0
print(f"shallow copy of {n} rows: {shallow_time*1e6:.1f} us")
print(f"deep copy of {n} rows:    {deep_time*1e3:.1f} ms  ({deep_time/shallow_time:.0f}x slower)")

print("\n== __slots__ versus a per-instance dict")
class WithDict:
    def __init__(self, x, y):
        self.x = x
        self.y = y

class WithSlots:
    __slots__ = ("x", "y")

    def __init__(self, x, y):
        self.x = x
        self.y = y

print("instance size, dict:", sys.getsizeof(WithDict(1, 2)),
      "| slots:", sys.getsizeof(WithSlots(1, 2)))
print("instance __dict__ size:", sys.getsizeof(WithDict(1, 2).__dict__),
      "| slots has no __dict__:", not hasattr(WithSlots(1, 2), "__dict__"))

count = 200_000
for cls, label in ((WithDict, "with __dict__"), (WithSlots, "with __slots__")):
    tracemalloc.start()
    kept = [cls(k, k) for k in range(count)]
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    print(f"{label}: {count} instances, peak {peak/1e6:.1f} MB, {peak/count:.0f} bytes each")
    del kept

print("\n== slots refuse attributes nobody declared")
try:
    WithSlots(1, 2).z = 3
except AttributeError as e:
    print("s.z = 3 ->", type(e).__name__, e)
