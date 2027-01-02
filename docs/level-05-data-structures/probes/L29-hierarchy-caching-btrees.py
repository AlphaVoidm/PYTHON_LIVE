"""Memory hierarchies, caching, B-trees, external sorting and kd-trees."""

import array
import bisect
import heapq
import math
import random
import time
from collections import deque


def timed(fn, repeats=3):
    best = float("inf")
    for _ in range(repeats):
        t0 = time.perf_counter()
        fn()
        best = min(best, time.perf_counter() - t0)
    return best


rng = random.Random(53)

print("== spatial locality: the same number of reads, two access orders")
N = 8_000_000
buf = array.array("q", range(N))
SEQ = array.array("q", range(0, N, 8))                    # 1,000,000 sequential reads
rnd_idx = array.array("q", (rng.randrange(N) for _ in range(1_000_000)))
acc = 0


def seq_scan():
    global acc
    s = 0
    for i in SEQ:
        s += buf[i]
    acc += s


def rand_scan():
    global acc
    s = 0
    for i in rnd_idx:
        s += buf[i]
    acc += s


t_seq = timed(seq_scan)
t_rand = timed(rand_scan)
print(f"   buffer: {len(buf):,} int64 = {len(buf)*8/1e6:.0f} MB, 1,000,000 reads each")
print(f"   sequential: {t_seq*1e3:7.2f} ms ({t_seq/1e6*1e9:5.1f} ns per read)")
print(f"   random:     {t_rand*1e3:7.2f} ms ({t_rand/1e6*1e9:5.1f} ns per read)")
print(f"   ratio: {t_rand/t_seq:.1f}x slower when nothing is adjacent")

print("\n== cache replacement policies on a skewed trace (GTG 15.2.2)")
ITEMS, TRACE, CACHE = 20_000, 200_000, 500
weights = [1.0 / (i + 1) ** 1.0 for i in range(ITEMS)]
trace = rng.choices(range(ITEMS), weights=weights, k=TRACE)


class LRUCache:
    def __init__(self, size):
        self.size, self.d, self.hits = size, {}, 0

    def get(self, k):
        d = self.d
        if k in d:
            d[k] = d.pop(k)          # move to the end: O(1) thanks to the dict
            self.hits += 1
            return True
        if len(d) >= self.size:
            d.pop(next(iter(d)))     # evict the oldest
        d[k] = True
        return False


class FIFOCache:
    def __init__(self, size):
        self.size, self.q, self.s, self.hits = size, deque(), set(), 0

    def get(self, k):
        if k in self.s:
            self.hits += 1
            return True
        if len(self.s) >= self.size:
            self.s.discard(self.q.popleft())
        self.s.add(k)
        self.q.append(k)
        return False


class LFUCache:
    """approximate LFU: evict a random member of the largest count bucket that is not the top."""
    def __init__(self, size):
        self.size, self.counts, self.hits = size, {}, 0

    def get(self, k):
        if k in self.counts:
            self.counts[k] += 1
            self.hits += 1
            return True
        if len(self.counts) >= self.size:
            victim = min(self.counts, key=self.counts.get)
            del self.counts[victim]
        self.counts[k] = 1
        return False


class RandomCache:
    """O(1) random eviction: a list with swap-remove, plus a position map."""
    def __init__(self, size):
        self.size, self.lst, self.pos, self.hits = size, [], {}, 0

    def get(self, k):
        if k in self.pos:
            self.hits += 1
            return True
        if len(self.lst) >= self.size:
            i = rng.randrange(len(self.lst))
            victim = self.lst[i]
            self.lst[i] = self.lst[-1]
            self.pos[self.lst[i]] = i
            self.lst.pop()
            del self.pos[victim]
        self.pos[k] = len(self.lst)
        self.lst.append(k)
        return False


print(f"   {TRACE:,} accesses over {ITEMS:,} items, cache holds {CACHE} (2.5% of the key space)")
print(f"   {'policy':>10} {'hits':>8} {'hit rate':>9} {'time ms':>9}")
for cls in (LRUCache, FIFOCache, LFUCache, RandomCache):
    c = cls(CACHE)
    t = timed(lambda: [c.get(k) for k in trace], repeats=1)
    print(f"   {cls.__name__[:-5]:>10} {c.hits:8,} {c.hits/TRACE*100:8.1f}% {t*1e3:9.1f}")
print(f"   an infinite cache would hit {TRACE - ITEMS:,} times ({100*(TRACE-ITEMS)/TRACE:.1f}%),")
print(f"   and a cache of {CACHE} holds {CACHE/ITEMS*100:.1f}% of the items")

print("\n== B-tree versus a sorted array: counting block transfers (GTG 15.3)")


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
        self.visits = 0

    def insert(self, key):
        node = self.root
        path = []
        while node.children:
            path.append(node)
            i = bisect.bisect_left(node.keys, key)
            node = node.children[i]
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
            self.visits += 1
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


NB = 300_000
keys = rng.sample(range(10 * NB), NB)
bt = BTree(256)
t_build = timed(lambda: [bt.insert(k) for k in keys], repeats=1)
ordered = sorted(keys)
probes = [rng.randrange(10 * NB) for _ in range(20_000)]
bt.visits = 0
t_bt = timed(lambda: [bt.search(k) for k in probes], repeats=1) / len(probes) * 1e6
visits_final = bt.visits / len(probes)
t_bis = timed(lambda: [bisect.bisect_left(ordered, k) for k in probes], repeats=3) / len(probes) * 1e6
print(f"   {NB:,} keys: B-tree of order 256 has height {bt.height()} (build {t_build*1e3:.0f} ms)")
print(f"   search: {visits_final:.2f} node visits per lookup, {t_bt:.3f} us")
print(f"   sorted array + bisect: {math.log2(NB):.1f} probes per lookup, {t_bis:.3f} us")
print(f"   a binary search visits one node per comparison (about {math.log2(NB):.0f} nodes for these keys),")
print(f"   so the B-tree needs {math.log2(NB)/visits_final:.0f}x fewer node accesses; if each node access were a disk")
print(f"   seek, that factor would be the whole story. In memory it is not: bisect is {t_bt/t_bis:.1f}x faster.")

print("\n== external-memory sorting: chunks, runs and a multiway merge (GTG 15.4)")
NS = 1_000_000
data = [rng.randrange(1 << 30) for _ in range(NS)]
CHUNK = 100_000


def external_sort(values, chunk):
    runs = []
    transfers = 0
    for start in range(0, len(values), chunk):
        run = sorted(values[start:start + chunk])
        runs.append(run)
        transfers += 2                       # one read of the chunk, one write of the run
    merged = list(heapq.merge(*runs))
    transfers += len(runs) * 2 + 1           # reopen each run, write the output
    return merged, transfers, len(runs)


t_ext = timed(lambda: external_sort(data, CHUNK), repeats=1)
merged, transfers, runs = external_sort(data, CHUNK)
t_mem = timed(lambda: sorted(data), repeats=3)
assert merged == sorted(data)
print(f"   {NS:,} values, chunks of {CHUNK:,} -> {runs} sorted runs")
print(f"   external sort: {t_ext*1e3:7.1f} ms, {transfers} block transfers of {CHUNK*8//1000} kB")
print(f"   sorted() in memory: {t_mem*1e3:5.1f} ms, {NS*8/1e6:.1f} MB read once")
print(f"   ratio: {t_ext/t_mem:.1f}x slower, which is the price of the merge: {runs} input streams and")
print(f"   n log2 d = {NS * math.log2(runs):,.0f} additional comparisons on top of the chunk sorts")

print("\n== kd-trees: spatial queries without scanning (TADM 15.6)")
NP = 100_000
points = [(rng.random(), rng.random()) for _ in range(NP)]


class KdNode:
    __slots__ = ("point", "axis", "left", "right")

    def __init__(self, point, axis):
        self.point = point
        self.axis = axis
        self.left = None
        self.right = None


def build_kd(pts, depth=0):
    if not pts:
        return None
    axis = depth % 2
    pts.sort(key=lambda p: p[axis])
    mid = len(pts) // 2
    node = KdNode(pts[mid], axis)
    node.left = build_kd(pts[:mid], depth + 1)
    node.right = build_kd(pts[mid + 1:], depth + 1)
    return node


t_kd = timed(lambda: build_kd(points[:]), repeats=1)
tree = build_kd(points[:])
print(f"   {NP:,} points, kd-tree built in {t_kd*1e3:.0f} ms (median splits, alternating axis)")


def range_query(node, lo, hi, out, counter):
    if node is None:
        return
    counter[0] += 1
    x, y = node.point
    if lo[0] <= x <= hi[0] and lo[1] <= y <= hi[1]:
        out.append(node.point)
    axis = node.axis
    if lo[axis] <= node.point[axis]:
        range_query(node.left, lo, hi, out, counter)
    if node.point[axis] <= hi[axis]:
        range_query(node.right, lo, hi, out, counter)


boxes = []
for _ in range(200):
    x0, y0 = rng.random(), rng.random()
    size = rng.choice([0.002, 0.01, 0.05])
    boxes.append(((x0, y0), (x0 + size, y0 + size)))

counter = [0]
res_kd = []
t_rq = time.perf_counter()
for lo, hi in boxes:
    out = []
    range_query(tree, lo, hi, out, counter)
    res_kd.append(out)
t_rq = time.perf_counter() - t_rq
t_scan = timed(lambda: [[p for p in points if lo[0] <= p[0] <= hi[0] and lo[1] <= p[1] <= hi[1]]
                        for lo, hi in boxes], repeats=1)
total_found = sum(len(r) for r in res_kd)
print(f"   200 box queries returning {total_found:,} points:")
print(f"     kd-tree: {t_rq*1e3:7.1f} ms, {counter[0]/200:,.0f} nodes visited per query")
print(f"     linear scan: {t_scan*1e3:7.1f} ms, {NP:,} points examined per query ({t_scan/t_rq:.0f}x)")


def kd_nn(node, target, best, counter):
    if node is None:
        return best
    counter[0] += 1
    dx, dy = node.point[0] - target[0], node.point[1] - target[1]
    d = dx * dx + dy * dy
    if d < best[0]:
        best = (d, node.point)
    axis = node.axis
    diff = target[axis] - node.point[axis]
    near, far = (node.left, node.right) if diff < 0 else (node.right, node.left)
    best = kd_nn(near, target, best, counter)
    if diff * diff < best[0]:
        best = kd_nn(far, target, best, counter)
    return best


targets = [(rng.random(), rng.random()) for _ in range(200)]
counter2 = [0]
t_nn = time.perf_counter()
nn_kd = [kd_nn(tree, t, (float("inf"), None), counter2)[1] for t in targets]
t_nn = time.perf_counter() - t_nn
t_bf = timed(lambda: [min(points, key=lambda p: (p[0]-t[0])**2 + (p[1]-t[1])**2) for t in targets], repeats=1)
brute = [min(points, key=lambda p: (p[0]-t[0])**2 + (p[1]-t[1])**2) for t in targets]
assert nn_kd == brute, "kd-tree nearest neighbour disagrees with brute force"
print(f"   200 nearest-neighbour queries, all agreeing with brute force:")
print(f"     kd-tree: {t_nn*1e3:7.1f} ms, {counter2[0]/200:,.0f} nodes visited per query")
print(f"     brute force: {t_bf*1e3:7.1f} ms ({NP:,} distances per query, {t_bf/t_nn:.0f}x)")
