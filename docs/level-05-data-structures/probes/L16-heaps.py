"""Priority queues: unsorted list, sorted list, and heap, all measured."""

import bisect
import heapq
import itertools
import random
import time


def timed(fn, repeat=3):
    best = float("inf")
    for _ in range(repeat):
        t0 = time.perf_counter()
        fn()
        best = min(best, time.perf_counter() - t0)
    return best


rng = random.Random(4)


def data(n):
    return [rng.randrange(10 * n) for _ in range(n)]


print("== three implementations, one mixed workload (n inserts + n extract-mins)")
print(f"{'n':>8} {'unsorted list':>15} {'sorted list':>14} {'heap (heapq)':>15}")
for n in (5_000, 10_000, 20_000):
    values = data(n)

    def unsorted_run(values=values):
        q = []
        for v in values:
            q.append(v)                       # O(1) insert
        out = []
        for _ in range(len(values)):
            smallest = min(range(len(q)), key=q.__getitem__)
            out.append(q.pop(smallest))       # O(n) remove
        return out

    def sorted_run(values=values):
        q = []
        for v in values:
            bisect.insort(q, v)               # O(n) insert
        out = []
        for _ in range(len(values)):
            out.append(q.pop(0))              # O(1) remove, but pop(0) shifts
        return out

    def heap_run(values=values):
        q = list(values)
        heapq.heapify(q)
        out = []
        for _ in range(len(values)):
            out.append(heapq.heappop(q))
        return out

    a = timed(unsorted_run, repeat=1)
    b = timed(sorted_run, repeat=1)
    c = timed(heap_run, repeat=1)
    assert unsorted_run() == sorted_run() == heap_run()
    print(f"{n:8} {a*1e3:12.1f} ms {b*1e3:11.1f} ms {c*1e3:12.2f} ms")

print("\n== bottom-up construction versus n pushes")
print(f"{'n':>9} {'heapify':>11} {'n pushes':>11} {'ratio':>7}")
for n in (200_000, 400_000, 800_000):
    values = data(n)
    t_heapify = timed(lambda: heapq.heapify(list(values)), repeat=3)

    def push_all(values=values):
        q = []
        for v in values:
            heapq.heappush(q, v)
        return q

    t_push = timed(push_all, repeat=3)
    print(f"{n:9} {t_heapify*1e3:8.2f} ms {t_push*1e3:8.2f} ms {t_push/t_heapify:6.1f}x")

print("\n== counting the sifts, not just the seconds")
def sift_down(heap, start, comparisons):
    n = len(heap)
    root = start
    while 2 * root + 1 < n:
        child = 2 * root + 1
        comparisons += 1
        if child + 1 < n and heap[child + 1] < heap[child]:
            child += 1
        comparisons += 1
        if heap[root] <= heap[child]:
            break
        heap[root], heap[child] = heap[child], heap[root]
        root = child
    return comparisons


def build_bottom_up(values):
    heap = list(values)
    comparisons = 0
    for start in range(len(heap) // 2 - 1, -1, -1):
        comparisons = sift_down(heap, start, comparisons)
    return heap, comparisons


def build_by_pushing(values):
    heap = []
    comparisons = 0
    for v in values:
        heap.append(v)
        pos = len(heap) - 1
        while pos > 0:
            parent = (pos - 1) // 2
            comparisons += 1
            if heap[parent] <= heap[pos]:
                break
            heap[parent], heap[pos] = heap[pos], heap[parent]
            pos = parent
    return heap, comparisons


print(f"{'n':>8} {'bottom-up comparisons':>24} {'push comparisons':>18} {'ratio':>7}")
for n in (1_023, 4_095, 16_383, 65_535):
    values = data(n)
    heap_b, c_bottom = build_bottom_up(values)
    heap_p, c_push = build_by_pushing(values)
    assert heap_b[0] == min(values) and heap_p[0] == min(values)
    print(f"{n:8} {c_bottom:21,} {c_push:18,} {c_push/c_bottom:6.1f}x")

print("\n== the same comparison, on the input that makes pushing expensive")
print("   (keys arriving in decreasing order: every insertion sifts to the root)")
print(f"{'n':>8} {'bottom-up comparisons':>24} {'push comparisons':>18} {'ratio':>7}")
for n in (1_023, 16_383, 65_535):
    values = sorted(data(n), reverse=True)
    heap_b, c_bottom = build_bottom_up(values)
    heap_p, c_push = build_by_pushing(values)
    print(f"{n:8} {c_bottom:21,} {c_push:18,} {c_push/c_bottom:6.1f}x")

print("\n== keeping the smallest at the end does not rescue the sorted list")
for n in (5_000, 10_000):
    values = data(n)

    def sorted_reversed(values=values):
        q = []
        for v in values:
            bisect.insort(q, -v)      # descending by value, so min is at the end
        out = []
        for _ in range(len(values)):
            out.append(-q.pop())      # O(1) removal, no shifting
        return out

    assert sorted_reversed() == sorted(values)
    t = timed(sorted_reversed, repeat=1)
    print(f"   n={n:6}: descending list with pop() {t*1e3:7.1f} ms (the insort is still O(n))")

print("\n== the heap property and the packing, checked on a random array")
n = 10_000
values = data(n)
heapq.heapify(values)
violations = sum(1 for i in range(n)
                 if any(values[c] < values[i] for c in (2*i+1, 2*i+2) if c < n))
print(f"   heap-order violations among {n} nodes: {violations}")
print(f"   nodes stored in indices 0..{n-1}: exactly {n} slots, no gaps (compare L13's 1,048,576)")
print(f"   root is the minimum: {values[0] == min(values)}")
print(f"   last index {n-1} is a leaf: its children would be at {2*(n-1)+1} and {2*(n-1)+2}, both past the end")

print("\n== depth of a sift is log2(n), and it is the whole cost model")
for n in (1_000, 1_000_000):
    print(f"   n={n:8}: floor(log2(n)) = {n.bit_length()-1} levels below the root")

print("\n== heapq takes elements as their own keys")
queue = []
try:
    heapq.heappush(queue, (1, {"job": "pay rent"}))
    heapq.heappush(queue, (1, {"job": "buy milk"}))
except TypeError as exc:
    print(f"   two equal priorities with dict payloads: TypeError: {exc}")
counter = itertools.count()
queue = []
heapq.heappush(queue, (1, next(counter), "pay rent"))
heapq.heappush(queue, (1, next(counter), "buy milk"))
heapq.heappush(queue, (0, next(counter), "call back the client"))
while queue:
    print("   popped:", heapq.heappop(queue))

print("\n== heapsort is a heap plus n removals")
for n in (200_000, 400_000):
    values = data(n)

    def heapsort(values=values):
        q = list(values)
        heapq.heapify(q)
        return [heapq.heappop(q) for _ in range(len(q))]

    t_heapsort = timed(heapsort, repeat=1)
    t_sorted = timed(lambda: sorted(values), repeat=3)
    assert heapsort() == sorted(values)
    print(f"   n={n:7}: heapsort {t_heapsort*1e3:8.1f} ms | sorted() {t_sorted*1e3:6.1f} ms | {t_heapsort/t_sorted:.1f}x")
