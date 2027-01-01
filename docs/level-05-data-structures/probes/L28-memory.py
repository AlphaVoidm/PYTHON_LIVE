"""Reference counts, cycles and fragmentation: how CPython actually manages memory."""

import gc
import sys
import time
import tracemalloc
import weakref


def rss_mb():
    """current resident set size; ru_maxrss is a high-water mark and never falls."""
    with open("/proc/self/status") as fh:
        for line in fh:
            if line.startswith("VmRSS:"):
                return int(line.split()[1]) / 1024
    return float("nan")


def timed(fn, repeats=3):
    best = float("inf")
    for _ in range(repeats):
        t0 = time.perf_counter()
        fn()
        best = min(best, time.perf_counter() - t0)
    return best


print("== reference counts: an O(1) field on every object (GTG 15.1.2)")
x = []
print(f"   after `x = []`:                 getrefcount = {sys.getrefcount(x)}")
y = x
print(f"   after `y = x`:                  getrefcount = {sys.getrefcount(x)}")
container = [x, x]
print(f"   after two slots in a list hold it: getrefcount = {sys.getrefcount(x)}")
del y
print(f"   after `del y`:                  getrefcount = {sys.getrefcount(x)}")
container.clear()
print(f"   after clearing the list:        getrefcount = {sys.getrefcount(x)}")
print("   (GTG p. 701: the argument to getrefcount itself is one more reference, hence the +1)")
print(f"   small integers are shared: getrefcount(5) = {sys.getrefcount(5):,} in this build — a")
print("   sentinel for an immortal object, not a count that can reach zero (3.12's PEP 683 scheme,")
print("   backported here), so getrefcount is meaningless for cached ints and interned strings")


class Node:
    __slots__ = ("name", "peer", "__weakref__")

    def __init__(self, name):
        self.name = name
        self.peer = None


print("\n== cycles: reference counting alone cannot free these (GTG p. 701)")
a, b = Node("a"), Node("b")
a.peer, b.peer = b, a
wa, wb = weakref.ref(a), weakref.ref(b)
print(f"   two nodes referencing each other: refcounts {sys.getrefcount(a)-1} and {sys.getrefcount(b)-1}")
del a, b
gc.collect()
print(f"   after `del a, b` plus gc.collect(): weakrefs alive? {wa() is not None or wb() is not None}")

alive_without_gc = []
gc.disable()
cycles = []
for i in range(20_000):
    p, q = Node(i), Node(i)
    p.peer, q.peer = q, p
    cycles.append(weakref.ref(p))
del p, q
survivors_before = sum(1 for w in cycles if w() is not None)
cp0 = time.perf_counter()
collected = gc.collect()
t_collect = time.perf_counter() - cp0
survivors_after = sum(1 for w in cycles if w() is not None)
gc.enable()
print(f"   20,000 two-node cycles, GC switched off and the list dropped:")
print(f"     cycles still alive before collect: {survivors_before:,}")
print(f"     gc.collect() returned {collected:,} unreachable objects in {t_collect*1e3:.1f} ms")
print(f"     cycles still alive after collect:  {survivors_after:,}")

print("\n== what the cyclic collector costs when you allocate a lot")
CHURN = 400_000


def churn():
    out = []
    for i in range(CHURN):
        d = {"i": i, "s": str(i)}
        out.append(d)
    return len(out)


gc.collect()
stats0 = gc.get_stats()
t_gc_on = timed(churn)
stats1 = gc.get_stats()
counts_on = gc.get_count()
gc.disable()
t_gc_off = timed(churn)
gc.enable()
print(f"   allocating {CHURN:,} small dicts: {t_gc_on*1e3:7.1f} ms with the collector enabled")
print(f"   the same with gc.disable():        {t_gc_off*1e3:7.1f} ms  ({t_gc_on/t_gc_off:.2f}x)")
print(f"   collection counters after the run (gen0, gen1, gen2): {counts_on}")
for gen in range(3):
    d = stats1[gen]["collections"] - stats0[gen]["collections"]
    c = stats1[gen]["collected"] - stats0[gen]["collected"]
    print(f"   generation {gen}: {d:5,} collections, {c:8,} objects collected")
print(f"   thresholds: {gc.get_threshold()}, so gen0 fills every {gc.get_threshold()[0]} net allocations")

print("\n== object overhead: what a Python object costs before it stores anything")
import array

objects = [
    ("int 0", 0), ("int 2**70", 2**70), ("float", 1.5), ("bool", True),
    ("empty str ''", ""), ("str 'ab'", "ab"), ("str 'abcd'", "abcd"),
    ("empty tuple ()", ()), ("tuple (1,2,3)", (1, 2, 3)),
    ("empty list []", []), ("list [1,2,3]", [1, 2, 3]),
    ("empty dict {}", {}), ("dict {1:1}", {1: 1}), ("empty set()", set()),
    ("bytes b''", b""), ("array('i')", array.array("i")),
]
print(f"   {'object':>18} {'sys.getsizeof':>15}")
for name, obj in objects:
    print(f"   {name:>18} {sys.getsizeof(obj):15,}")
print(f"   a one-character string is {sys.getsizeof('a')} bytes; the character is 1, the rest is header and cache")

print("\n== growth per element, which is what actually dominates")
for n in (1, 10, 100, 1_000, 100_000):
    lst = [0] * n
    dct = {i: 0 for i in range(n)}
    print(f"   n = {n:7,}: list {sys.getsizeof(lst):10,} bytes ({sys.getsizeof(lst)/n:6.1f}/elem) | "
          f"dict {sys.getsizeof(dct):10,} bytes ({sys.getsizeof(dct)/n:6.1f}/entry)")

print("\n== the call stack is memory too (GTG 15.1.3)")


def recurse(n):
    if n == 0:
        return 0
    return recurse(n - 1) + 1


gc.collect()
tracemalloc.start()
base = tracemalloc.get_traced_memory()[0]
recurse(500)
peak = tracemalloc.get_traced_memory()[1]
tracemalloc.stop()
deep = 0
try:
    recurse(900)
    deep = 900
except RecursionError:
    pass
print(f"   a 500-deep recursion added {peak-base:,} bytes at its peak "
      f"({(peak-base)/500:,.0f} bytes per frame, as tracemalloc sees it)")
print(f"   that figure is a floor, not the cost: CPython 3.11 runs Python calls on the interpreter's")
print(f"   own stack, which tracemalloc does not track. The ceiling is: recursion limit {sys.getrecursionlimit()},")
print(f"   and a 900-deep recursion {'succeeded' if deep == 900 else 'raised RecursionError'}")

print("\n== a cache with strong references is a leak; weak references are not")


class Entry:
    __slots__ = ("key", "payload", "__weakref__")

    def __init__(self, key):
        self.key = key
        self.payload = bytearray(200)


strong = {}
weak = {}
for i in range(20_000):
    strong[i] = Entry(i)
    weak[i] = weakref.ref(Entry(i))
gc.collect()
strong_alive = len(strong)
weak_alive = sum(1 for w in weak.values() if w() is not None)
print(f"   20,000 entries: strong cache holds {strong_alive:,} objects, "
      f"weak cache holds {weak_alive:,} (the objects were dropped on creation)")
del strong
gc.collect()
weak_alive = sum(1 for w in weak.values() if w() is not None)
print(f"   after dropping the strong cache: {weak_alive:,} still alive")

print("\n== does freeing return memory to the operating system?")
gc.collect()
before = rss_mb()
big = bytearray(50_000_000)
with_big = rss_mb()
del big
gc.collect()
after_big = rss_mb()
print(f"   baseline RSS {before:6.1f} MB; one 50 MB bytearray -> {with_big:6.1f} MB; freed -> {after_big:6.1f} MB")
print(f"   a single large allocation is returned: {with_big-after_big:.1f} MB came back")

before = rss_mb()
block = [bytearray(1000) for _ in range(200_000)]      # ~200 MB in 1 kB pieces
after_alloc = rss_mb()
del block
gc.collect()
after_free = rss_mb()
print(f"   200,000 x 1 kB objects: RSS {before:6.1f} -> {after_alloc:6.1f} -> {after_free:6.1f} MB")
print(f"   returned to the OS: {after_alloc-after_free:.1f} MB of {after_alloc-before:.1f} MB "
      f"({100*(after_alloc-after_free)/(after_alloc-before):.0f}%)")

block = [bytearray(1000) for _ in range(200_000)]
again = rss_mb()
del block
gc.collect()
print(f"   allocating the same 200,000 objects again took RSS to {again:6.1f} MB "
      f"({again-after_free:+.1f} MB), so the memory was reused rather than re-requested")
print("   CPython's small-object allocator keeps arenas and glibc keeps freed chunks; the process")
print("   holds a high-water mark even though the objects are gone")
