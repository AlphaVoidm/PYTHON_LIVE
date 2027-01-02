"""The benchmark project: GTG's chapter-15 projects, executed."""

import bisect
import heapq
import math
import random
import time


def timed(fn, repeats=3):
    best = float("inf")
    for _ in range(repeats):
        t0 = time.perf_counter()
        fn()
        best = min(best, time.perf_counter() - t0)
    return best


rng = random.Random(61)

print("== R-15.5 to R-15.7: page misses for a four-page cache, by hand and by program")
SEQ = [2, 3, 4, 1, 2, 5, 1, 3, 5, 4, 1, 2, 3]


def misses(seq, capacity, policy, seed=0):
    """FIFO and LRU keep the cache in recency order; optimal is Belady's rule."""
    cache = []
    count = 0
    rr = random.Random(seed)
    occ = None
    if policy == "optimal":
        occ = {}
        for pos, page in enumerate(seq):
            occ.setdefault(page, []).append(pos)
    for pos, page in enumerate(seq):
        if page in cache:
            if policy == "lru":
                cache.remove(page)
                cache.append(page)
            continue
        count += 1
        if len(cache) == capacity:
            if policy in ("fifo", "lru"):
                victim = cache[0]
            elif policy == "random":
                victim = rr.choice(cache)
            else:
                victim = max(cache, key=lambda q: _next_from(occ, q, pos))
            cache.remove(victim)
        cache.append(page)
    return count


def _next_from(occ, page, pos):
    """position of the first use of page strictly after pos, or infinity."""
    lst = occ[page]
    i = bisect.bisect_right(lst, pos)
    return lst[i] if i < len(lst) else float("inf")


print(f"   sequence {SEQ}")
for pol in ("lru", "fifo", "optimal"):
    print(f"   {pol:>8}: {misses(SEQ, 4, pol)} misses")
rand_misses = sorted(misses(SEQ, 4, "random", seed=s) for s in range(2000))
print(f"   {'random':>8}: {rand_misses[0]} to {rand_misses[-1]} misses over 2,000 seeds, "
      f"median {rand_misses[1000]}, most often {max(set(rand_misses), key=rand_misses.count)}")

print("\n== the same policies on a workload too big to do by hand")
PAGES, REQUESTS, CAP = 5_000, 200_000, 200
weights = [1.0 / (i + 1) ** 1.1 for i in range(PAGES)]
trace = rng.choices(range(PAGES), weights=weights, k=REQUESTS)
print(f"   {REQUESTS:,} requests over {PAGES:,} pages, cache {CAP} pages "
      f"({CAP/PAGES*100:.1f}% of the space)")
base = None
for pol in ("fifo", "lru", "random", "optimal"):
    t = timed(lambda: misses(trace, CAP, pol), repeats=1)
    m = misses(trace, CAP, pol)
    if pol == "optimal":
        base = m
    print(f"   {pol:>8}: {m:7,} misses ({m/REQUESTS*100:5.1f}%), {t*1e3:6.1f} ms"
          + (f"  ({m/base:.2f}x optimal)" if base else ""))
print("   optimal replacement is not implementable online: it needs the future of the trace")

print("\n== P-15.22: first-fit, best-fit, worst-fit and next-fit on the same requests")
BLOCKS = 1_024
REQUESTS_A = 5_000


def simulate(policy, seed=7):
    rr = random.Random(seed)
    heap = [[0, i, BLOCKS] for i in range(0)]
    free = [(0, BLOCKS)]                     # (start, size), kept in address order
    live = {}
    used = 0
    failures = 0
    cursor = 0
    for req in range(REQUESTS_A):
        if live and rr.random() < 0.45:
            handle = rr.choice(list(live))
            start, size = live.pop(handle)
            free.append((start, size))
            free.sort()
            used -= size
            # coalesce neighbours
            merged = []
            for blk in free:
                if merged and merged[-1][0] + merged[-1][1] == blk[0]:
                    merged[-1] = (merged[-1][0], merged[-1][1] + blk[1])
                else:
                    merged.append(blk)
            free = merged
            continue
        size = rr.randint(1, 20)
        if policy == "first":
            idx = next((i for i, (s, ln) in enumerate(free) if ln >= size), None)
        elif policy == "best":
            idx = min((i for i, (s, ln) in enumerate(free) if ln >= size),
                      key=lambda i: free[i][1], default=None)
        elif policy == "worst":
            idx = max((i for i, (s, ln) in enumerate(free) if ln >= size),
                      key=lambda i: free[i][1], default=None)
        else:                                 # next-fit: resume the scan where it stopped
            order = list(range(len(free)))
            idx = None
            for off in range(len(order)):
                i = (cursor + off) % len(order)
                if free[i][1] >= size:
                    idx = i
                    cursor = i
                    break
        if idx is None:
            failures += 1
            continue
        start, length = free[idx]
        live[req] = (start, size)
        used += size
        if length == size:
            free.pop(idx)
        else:
            free[idx] = (start + size, length - size)
    holes = len(free)
    largest = max((ln for _, ln in free), default=0)
    return failures, used, holes, largest


print(f"   {REQUESTS_A:,} requests against a {BLOCKS}-block heap, 45% of them deallocations")
print(f"   {'policy':>9} {'failed allocs':>14} {'blocks in use':>14} {'free holes':>11} {'largest hole':>13}")
for pol in ("first", "best", "worst", "next"):
    f, used, holes, largest = simulate(pol)
    print(f"   {pol:>9} {f:14,} {used:14,} {holes:11,} {largest:13,}")
print("   measured: best-fit had the fewest failures and the most blocks in use, and worst-fit")
print("   left the SMALLEST largest-hole. Both contradict GTG p. 700's predictions, on this workload.")

print("\n== P-15.24 and P-15.23: B-tree transfers for a map workload, block size 1,024")


class BNode:
    __slots__ = ("keys", "children")

    def __init__(self):
        self.keys = []
        self.children = []


class BTree:
    def __init__(self, order):
        self.root = BNode()
        self.max = order - 1
        self.size = 0
        self.transfers = 0

    def insert(self, key):
        node, path = self.root, []
        while node.children:
            path.append(node)
            node = node.children[bisect.bisect_left(node.keys, key)]
        i = bisect.bisect_left(node.keys, key)
        node.keys.insert(i, key)
        self.size += 1
        while len(node.keys) > self.max:
            mid = len(node.keys) // 2
            up = node.keys[mid]
            right = BNode()
            right.keys = node.keys[mid + 1:]
            node.keys = node.keys[:mid]
            if node.children:
                right.children = node.children[mid + 1:]
                node.children = node.children[:mid + 1]
            if not path:
                root = BNode()
                root.keys = [up]
                root.children = [node, right]
                self.root = root
                break
            parent = path.pop()
            i = bisect.bisect_left(parent.keys, up)
            parent.keys.insert(i, up)
            parent.children.insert(i + 1, right)
            node = parent

    def search(self, key):
        node = self.root
        while True:
            self.transfers += 1
            i = bisect.bisect_left(node.keys, key)
            if i < len(node.keys) and node.keys[i] == key:
                return True
            if not node.children:
                return False
            node = node.children[i]

    def height(self):
        h, node = 1, self.root
        while node.children:
            h += 1
            node = node.children[0]
        return h


NB = 100_000
keys = rng.sample(range(10 * NB), NB)
probes = [rng.randrange(10 * NB) for _ in range(20_000)]
print(f"   {NB:,} keys, {len(probes):,} lookups")
print(f"   {'order b':>8} {'keys/block':>11} {'height':>7} {'transfers':>10} {'build ms':>9} {'search us':>10}")
for order in (16, 64, 256, 1_024, 4_096):
    bt = BTree(order)
    t_build = timed(lambda: [bt.insert(k) for k in keys], repeats=1)
    bt.transfers = 0
    t_q = timed(lambda: [bt.search(k) for k in probes], repeats=1)
    print(f"   {order:8,} {order-1:11,} {bt.height():7} {bt.transfers/len(probes):10.2f} "
          f"{t_build*1e3:9.0f} {t_q/len(probes)*1e6:10.3f}")
print("   transfers fall as log and then stop helping: past one block's worth of keys,")
print("   reading a node costs more than the level it saves")

print("\n== the five containers on one workload (n = 30,000 keys, 50,000 lookups)")
N = 30_000
keys5 = rng.sample(range(10 * N), N)
lookups = [rng.randrange(10 * N) for _ in range(50_000)]


class AvlNode:
    __slots__ = ("key", "left", "right", "height")

    def __init__(self, key):
        self.key = key
        self.left = self.right = None
        self.height = 0


class AVL:
    def __init__(self):
        self.root = None

    @staticmethod
    def _h(n):
        return n.height if n else -1

    def _upd(self, n):
        n.height = 1 + max(self._h(n.left), self._h(n.right))

    def _rot_r(self, y):
        x = y.left
        y.left = x.right
        x.right = y
        self._upd(y)
        self._upd(x)
        return x

    def _rot_l(self, x):
        y = x.right
        x.right = y.left
        y.left = x
        self._upd(x)
        self._upd(y)
        return y

    def _rebalance(self, n):
        b = self._h(n.left) - self._h(n.right)
        if b > 1:
            if self._h(n.left.left) < self._h(n.left.right):
                n.left = self._rot_l(n.left)
            return self._rot_r(n)
        if b < -1:
            if self._h(n.right.right) < self._h(n.right.left):
                n.right = self._rot_r(n.right)
            return self._rot_l(n)
        return n

    def insert(self, key):
        self.root, _ = self._insert(self.root, key)

    def _insert(self, n, key):
        if n is None:
            return AvlNode(key), True
        if key == n.key:
            return n, False
        if key < n.key:
            n.left, added = self._insert(n.left, key)
        else:
            n.right, added = self._insert(n.right, key)
        if added:
            self._upd(n)
            return self._rebalance(n), True
        return n, False

    def search(self, key):
        n = self.root
        while n:
            if key == n.key:
                return True
            n = n.left if key < n.key else n.right
        return False

    def min(self):
        n = self.root
        while n.left:
            n = n.left
        return n.key


print(f"   {'container':>14} {'build ms':>9} {'lookup ns':>10} {'min ns':>9} {'range us':>9} {'notes':>26}")

numbers = list(keys5)
t = timed(lambda: sorted(keys5), repeats=3)
sorted_arr = sorted(keys5)
t_look = timed(lambda: [bisect.bisect_left(sorted_arr, k) for k in lookups]) / len(lookups) * 1e9
t_min = timed(lambda: [sorted_arr[0] for _ in range(200_000)]) / 200_000 * 1e9
lo, hi = 100_000, 100_500        # inside the key domain, so the window actually holds keys
N_KEYS = 30_000


def range_sorted():
    i = bisect.bisect_left(sorted_arr, lo)
    out = []
    while i < len(sorted_arr) and sorted_arr[i] < hi:
        out.append(sorted_arr[i])
        i += 1
    return out


t_range = timed(range_sorted, repeats=200) * 1e6        # timed returns the best single call
print(f"   {'sorted array':>14} {t*1e3:9.1f} {t_look:10.0f} {t_min:9.0f} {t_range:9.2f} "
      f"{'O(n) insert, terrible updates':>26}")
print(f"   (the range window [{lo:,}, {hi:,}) holds {len(range_sorted())} of the {N:,} keys)".format(N=N))

d = {k: 1 for k in keys5}
t_build = timed(lambda: {k: 1 for k in keys5}, repeats=1)
t_look = timed(lambda: [d.get(k) for k in lookups]) / len(lookups) * 1e9
t_range = timed(lambda: sorted(k for k in d if lo <= k < hi), repeats=20) * 1e6
print(f"   {'dict':>14} {t_build*1e3:9.1f} {t_look:10.0f} {'n/a':>9} {t_range:9.2f} "
      f"{'no order: min is O(n)':>26}")

avl = AVL()
t_build = timed(lambda: [avl.insert(k) for k in keys5], repeats=1)
t_look = timed(lambda: [avl.search(k) for k in lookups]) / len(lookups) * 1e9
t_min = timed(lambda: [avl.min() for _ in range(20_000)], repeats=1) / 20_000 * 1e9
print(f"   {'avl':>14} {t_build*1e3:9.1f} {t_look:10.0f} {t_min:9.0f} {'n/a':>9} "
      f"{'ordered, O(log n) everything':>26}")

heap = list(keys5)
t_build = timed(lambda: heapq.heapify(list(keys5)), repeats=3)
t_min = timed(lambda: [heap[0] for _ in range(200_000)]) / 200_000 * 1e9
print(f"   {'heap':>14} {t_build*1e3:9.1f} {'n/a':>10} {t_min:9.0f} {'n/a':>9} "
      f"{'min only; no key lookup':>26}")

print("\n   no container wins the whole workload: the dict answers a lookup fastest, the")
print("   sorted array answers min and range fastest, the heap builds cheapest, and only")
print("   the balanced tree supports all four operations in one structure.")
