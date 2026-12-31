"""Sorted maps by skip list, range queries, and sets as bit vectors."""

import math
import random
import sys
import time


def timed(fn, repeat=3):
    best = float("inf")
    for _ in range(repeat):
        t0 = time.perf_counter()
        fn()
        best = min(best, time.perf_counter() - t0)
    return best


rng = random.Random(7)


class _Node:
    __slots__ = ("key", "value", "next")

    def __init__(self, key, value=None, level=1):
        self.key = key
        self.value = value
        self.next = [None] * level


class SkipList:
    """the book's structure: lists S0..Sh, each a quarter of the size of the one below."""

    def __init__(self, p=0.5, max_level=32):
        self.p = p
        self.max_level = max_level
        self.head = _Node(None, level=max_level)
        self.level = 1
        self.size = 0
        self.comparisons = 0

    def _random_level(self):
        level = 1
        while rng.random() < self.p and level < self.max_level:
            level += 1
        return level

    def search(self, key):
        node = self.head
        for i in reversed(range(self.level)):
            while node.next[i] is not None and node.next[i].key < key:
                self.comparisons += 1
                node = node.next[i]
            self.comparisons += 1
        return node.next[0]

    def insert(self, key, value=None):
        update = [None] * self.max_level
        node = self.head
        for i in reversed(range(self.level)):
            while node.next[i] is not None and node.next[i].key < key:
                node = node.next[i]
            update[i] = node
        candidate = node.next[0]
        if candidate is not None and candidate.key == key:
            candidate.value = value
            return
        level = self._random_level()
        if level > self.level:
            for i in range(self.level, level):
                update[i] = self.head
            self.level = level
        new = _Node(key, value, level)
        for i in range(level):
            new.next[i] = update[i].next[i]
            update[i].next[i] = new
        self.size += 1

    def __len__(self):
        return self.size

    def range_query(self, lo, hi):
        """all entries with lo <= key < hi, in order."""
        out = []
        node = self.head
        for i in reversed(range(self.level)):
            while node.next[i] is not None and node.next[i].key < lo:
                node = node.next[i]
        node = node.next[0]
        while node is not None and node.key < hi:
            out.append(node.key)
            node = node.next[0]
        return out

    def levels(self):
        counts = {}
        node = self.head.next[0]
        while node is not None:
            counts[len(node.next)] = counts.get(len(node.next), 0) + 1
            node = node.next[0]
        return counts


print("== a skip list at p = 1/2")
print(f"{'n':>8} {'build ms':>10} {'search ms':>11} {'comparisons/search':>19} {'height':>7} {'log2(n)':>8}")
built = {}
for n in (10_000, 40_000, 160_000):
    keys = rng.sample(range(10 * n), n)
    skiplist = SkipList()
    t_build = timed(lambda: [skiplist.insert(k) for k in keys], repeat=1)
    probes = [rng.randrange(10 * n) for _ in range(2_000)]
    skiplist.comparisons = 0
    t_search = timed(lambda: [skiplist.search(k) for k in probes], repeat=1)
    per_search = skiplist.comparisons / len(probes)
    print(f"{n:8,} {t_build*1e3:10.1f} {t_search*1e3/len(probes)*1e9:8.0f} ns {per_search:19.1f} {skiplist.level:7} {math.log2(n):8.1f}")
    built[n] = skiplist

print("\n== the level distribution is geometric, with ratio p")
skiplist = SkipList()
for k in range(100_000):
    skiplist.insert(k)
counts = skiplist.levels()
total = sum(counts.values())
print(f"{'level':>6} {'nodes':>9} {'fraction':>10} {'(1/2)^level':>12}")
for level in range(1, skiplist.level + 1):
    nodes = counts.get(level, 0)
    print(f"{level:6} {nodes:9,} {nodes/total:10.4f} {0.5**level:12.4f}")

print("\n== a range query: skip list against a scan of a hash map")
n = 200_000
keys = rng.sample(range(100 * n), n)
skiplist = SkipList()
for k in keys:
    skiplist.insert(k)
hashmap = {k: True for k in keys}
lo, hi = 5_000_000, 5_000_000 + 50_000


def range_skiplist():
    return skiplist.range_query(lo, hi)


def range_dict_scan():
    return sorted(k for k in hashmap if lo <= k < hi)


t_skip = timed(range_skiplist, repeat=3)
t_scan = timed(range_dict_scan, repeat=3)
assert range_skiplist() == range_dict_scan()
print(f"   {len(range_skiplist())} keys in [{lo:,}, {hi:,}): skip list {t_skip*1e6:8.1f} us | dict scan {t_scan*1e6:8.1f} us | {t_scan/t_skip:.0f}x")

print("\n== searching a built structure: skip list, binary search, dict")
import bisect
import gc

print(f"{'n':>8} {'skip list':>12} {'bisect':>10} {'dict':>9}")
for n in (200_000, 400_000):
    keys = rng.sample(range(10 * n), n)
    gc_was = gc.isenabled()
    gc.disable()
    try:
        skiplist = SkipList()
        t_build = timed(lambda: [skiplist.insert(k) for k in keys], repeat=1)
    finally:
        if gc_was:
            gc.enable()
    ordered = sorted(keys)
    hashmap = {k: True for k in keys}
    probes = [rng.randrange(10 * n) for _ in range(20_000)]
    t_skip = timed(lambda: [skiplist.search(k) for k in probes], repeat=3) / len(probes) * 1e9
    t_bis = timed(lambda: [bisect.bisect_left(ordered, k) for k in probes], repeat=3) / len(probes) * 1e9
    t_dict = timed(lambda: [hashmap.get(k) for k in probes], repeat=3) / len(probes) * 1e9
    print(f"{n:8,} {t_skip:9.0f} ns {t_bis:7.0f} ns {t_dict:6.0f} ns   (build {t_build*1e3:.0f} ms)")

print("\n== sets as bit vectors (TADM 15.5)")
UNIVERSE = 1_000_000
a_members = set(rng.sample(range(UNIVERSE), 500_000))
b_members = set(rng.sample(range(UNIVERSE), 500_000))

a_bits = 0
for x in a_members:
    a_bits |= 1 << x
b_bits = 0
for x in b_members:
    b_bits |= 1 << x

print(f"   universe {UNIVERSE:,}; both subsets have {len(a_members):,} members")

t_union_set = timed(lambda: a_members | b_members, repeat=3)
t_inter_set = timed(lambda: a_members & b_members, repeat=3)
t_diff_set = timed(lambda: a_members - b_members, repeat=3)
t_union_bits = timed(lambda: a_bits | b_bits, repeat=3)
t_inter_bits = timed(lambda: a_bits & b_bits, repeat=3)
t_diff_bits = timed(lambda: a_bits ^ (a_bits & b_bits), repeat=3)
print(f"{'operation':>12} {'set of ints':>14} {'int as bitset':>15} {'speedup':>9}")
for name, ts, tb in (("union", t_union_set, t_union_bits),
                     ("intersection", t_inter_set, t_inter_bits),
                     ("difference", t_diff_set, t_diff_bits)):
    print(f"{name:>12} {ts*1e6:11.1f} us {tb*1e6:12.1f} us {ts/tb:8.1f}x")

print("\n   membership is the other way round")
probe_values = [rng.randrange(UNIVERSE) for _ in range(200_000)]
t_mem_set = timed(lambda: sum(1 for x in probe_values if x in a_members), repeat=3)
t_mem_bits = timed(lambda: sum(1 for x in probe_values if (a_bits >> x) & 1), repeat=3)
print(f"   200,000 membership tests: set {t_mem_set*1e3:6.1f} ms | bitset {t_mem_bits*1e3:6.1f} ms | {t_mem_bits/t_mem_set:.0f}x slower")

print("\n   space")
print(f"   int bitset holding 500,000 members: {sys.getsizeof(a_bits)/1e6:.3f} MB")
print(f"   set holding 500,000 members:        {sys.getsizeof(a_members)/1e6 + 500_000*32/1e6:.1f} MB (table + ~32 B per int)")

print("\n== Python's dict keeps insertion order, not sorted order")
d = {}
for word in ("zebra", "apple", "mango"):
    d[word] = len(word)
print("   insertion order:", list(d))
print("   sorted order:   ", sorted(d))
print("   OrderedDict's FIFO order is the same guarantee (GTG exercise C-10.49)")
