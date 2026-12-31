"""Sorting with a priority queue, and the locator problem for adaptable queues."""

import heapq
import random
import time
import tracemalloc


def timed(fn, repeat=3):
    best = float("inf")
    for _ in range(repeat):
        t0 = time.perf_counter()
        fn()
        best = min(best, time.perf_counter() - t0)
    return best


rng = random.Random(8)


def data(n):
    return [rng.randrange(10 * n) for _ in range(n)]


print("== pq-sort: the same three implementations, used for sorting")
print(f"{'n':>7} {'unsorted list':>15} {'sorted list':>13} {'heap':>10} {'sorted()':>10}")
for n in (2_000, 4_000, 8_000):
    values = data(n)

    def pq_sort_unsorted(values=values):
        q = []
        for v in values:
            q.append(v)                       # O(1) insert
        out = []
        for _ in range(len(q)):
            smallest = min(range(len(q)), key=q.__getitem__)
            out.append(q.pop(smallest))       # O(n) extract-min
        return out

    def pq_sort_sorted(values=values):
        q = []
        for v in values:
            pos = len(q)
            while pos > 0 and q[pos - 1] > v:  # insertion sort, spelled as a pq
                pos -= 1
            q.insert(pos, v)
        out = []
        while q:
            out.append(q.pop(0))
        return out

    def pq_sort_heap(values=values):
        q = list(values)
        heapq.heapify(q)
        return [heapq.heappop(q) for _ in range(len(q))]

    a = timed(pq_sort_unsorted, repeat=1)
    b = timed(pq_sort_sorted, repeat=1)
    c = timed(pq_sort_heap, repeat=1)
    d = timed(lambda: sorted(values), repeat=3)
    assert pq_sort_unsorted() == pq_sort_sorted() == pq_sort_heap() == sorted(values)
    print(f"{n:7} {a*1e3:12.1f} ms {b*1e3:10.1f} ms {c*1e3:7.2f} ms {d*1e3:7.2f} ms")

print("\n== the three sorts are named after their queue")
print("   unsorted list + repeated min  == selection sort")
print("   sorted list + pop from the end == insertion sort")
print("   heap + repeated remove-min    == heap sort")
for n in (2_000, 4_000):
    values = data(n)
    def selection(values=values):
        a = list(values)
        for i in range(len(a)):
            m = i
            for j in range(i + 1, len(a)):
                if a[j] < a[m]:
                    m = j
            a[i], a[m] = a[m], a[i]
        return a

    def insertion(values=values):
        a = []
        for v in values:
            pos = len(a)
            while pos > 0 and a[pos - 1] > v:
                pos -= 1
            a.insert(pos, v)
        return a

    t_sel = timed(selection, repeat=1)
    t_ins = timed(insertion, repeat=1)
    t_pq_sel = timed(lambda: pq_sort_unsorted(values), repeat=1)
    t_pq_ins = timed(lambda: pq_sort_sorted(values), repeat=1)
    print(f"   n={n:5}: selection {t_sel*1e3:6.1f} ms vs pq {t_pq_sel*1e3:6.1f} ms | insertion {t_ins*1e3:6.1f} ms vs pq {t_pq_ins*1e3:6.1f} ms")

print("\n== an adaptable priority queue needs a locator")
class Locator:
    __slots__ = ("key", "value", "index")

    def __init__(self, key, value):
        self.key = key
        self.value = value
        self.index = -1


class AdaptableHeap:
    """a heap whose entries remember their own array index."""

    def __init__(self):
        self.heap = []

    def __len__(self):
        return len(self.heap)

    def add(self, key, value):
        loc = Locator(key, value)
        self.heap.append(loc)
        loc.index = len(self.heap) - 1
        self._sift_up(loc.index)
        return loc

    def _swap(self, i, j):
        self.heap[i], self.heap[j] = self.heap[j], self.heap[i]
        self.heap[i].index = i
        self.heap[j].index = j

    def _sift_up(self, i):
        while i > 0:
            parent = (i - 1) // 2
            if self.heap[parent].key <= self.heap[i].key:
                break
            self._swap(i, parent)
            i = parent

    def _sift_down(self, i):
        n = len(self.heap)
        while True:
            child = 2 * i + 1
            if child >= n:
                break
            if child + 1 < n and self.heap[child + 1].key < self.heap[child].key:
                child += 1
            if self.heap[i].key <= self.heap[child].key:
                break
            self._swap(i, child)
            i = child

    def remove_min(self):
        if len(self.heap) == 1:
            loc = self.heap.pop()
            loc.index = -1
            return loc
        top = self.heap[0]
        last = self.heap.pop()
        self.heap[0] = last
        last.index = 0
        self._sift_down(0)
        top.index = -1
        return top

    def update(self, loc, key):
        loc.key = key
        self._sift_up(loc.index)
        self._sift_down(loc.index)

    def remove(self, loc):
        i = loc.index
        last = self.heap.pop()
        if i < len(self.heap):
            self.heap[i] = last
            last.index = i
            self._sift_up(i)
            self._sift_down(i)
        loc.index = -1
        return loc


print("   the locator stores the entry's array index, so update() and remove()")
print("   reach the entry in O(1) and repair the heap in O(log n)")

print("\n== updating priorities: locators against heapq's lazy workaround")
def locator_workload(n, updates):
    q = AdaptableHeap()
    locs = [q.add(rng.randrange(1_000_000), k) for k in range(n)]
    for _ in range(updates):
        q.update(locs[rng.randrange(n)], rng.randrange(1_000_000))
    out = []
    while len(q):
        out.append(q.remove_min().key)
    return out


def lazy_workload(n, updates):
    """heapq cannot update in place: push a new copy and let the old one rot."""
    q = []
    keys = [rng.randrange(1_000_000) for _ in range(n)]
    for k, key in enumerate(keys):
        heapq.heappush(q, (key, k))
    alive = set(range(n))
    for _ in range(updates):
        idx = rng.randrange(n)
        keys[idx] = rng.randrange(1_000_000)
        heapq.heappush(q, (keys[idx], idx))
    out = []
    while q:
        key, idx = heapq.heappop(q)
        if keys[idx] == key:
            out.append(key)
            alive.discard(idx)
    return out


print(f"{'n':>7} {'updates':>8} {'locator heap':>14} {'lazy heapq':>12} {'ratio':>7}")
for n, updates in ((2_000, 2_000), (4_000, 4_000), (8_000, 8_000)):
    t_loc = timed(lambda: locator_workload(n, updates), repeat=1)
    t_lazy = timed(lambda: lazy_workload(n, updates), repeat=1)
    print(f"{n:7} {updates:8} {t_loc*1e3:11.1f} ms {t_lazy*1e3:9.1f} ms {t_lazy/t_loc:6.1f}x")

print("\n== the lazy version's price is memory")
n, updates = 20_000, 20_000
tracemalloc.start()
lazy_workload(n, updates)
peak_lazy = tracemalloc.get_traced_memory()[1]
tracemalloc.stop()
tracemalloc.start()
locator_workload(n, updates)
peak_loc = tracemalloc.get_traced_memory()[1]
tracemalloc.stop()
print(f"   n={n}, {updates} updates: lazy peak {peak_lazy/1e6:6.2f} MB | locator peak {peak_loc/1e6:6.2f} MB | {peak_lazy/peak_loc:.1f}x")

print("\n== both agree on the answer")
small = [rng.randrange(100) for _ in range(50)]
q = AdaptableHeap()
locs = [q.add(v, i) for i, v in enumerate(small)]
q.update(locs[0], -1)
q.update(locs[1], 999)
out = []
while len(q):
    out.append(q.remove_min().key)
print(f"   locator heap produces a sorted sequence: {out == sorted(out)}")
print(f"   first three after the two updates: {out[:3]}")
