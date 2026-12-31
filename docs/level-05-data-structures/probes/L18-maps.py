"""Maps: unsorted list, sorted list with binary search, and dict."""

import bisect
import random
import sys
import time
import tracemalloc


def timed(fn, repeat=3):
    best = float("inf")
    for _ in range(repeat):
        t0 = time.perf_counter()
        fn()
        best = min(best, time.perf_counter() - t0)
    return best


print("== the word-frequency job, three ways")
rng = random.Random(31)
vocabulary = [f"w{i:04d}" for i in range(5_000)]
weights = [1.0 / (r + 1) ** 1.1 for r in range(len(vocabulary))]
document = rng.choices(vocabulary, weights=weights, k=200_000)
print(f"   {len(document):,} tokens drawn from a {len(vocabulary):,}-word vocabulary (zipf s=1.1)")


class UnsortedTableMap:
    def __init__(self):
        self.table = []

    def __setitem__(self, key, value):
        for item in self.table:
            if item[0] == key:
                item[1] = value
                return
        self.table.append([key, value])

    def __getitem__(self, key):
        for item in self.table:
            if item[0] == key:
                return item[1]
        raise KeyError(key)

    def __len__(self):
        return len(self.table)


class SortedTableMap:
    """keys kept sorted; lookups by binary search."""

    def __init__(self):
        self.keys = []
        self.values = []

    def __setitem__(self, key, value):
        i = bisect.bisect_left(self.keys, key)
        if i < len(self.keys) and self.keys[i] == key:
            self.values[i] = value
            return
        self.keys.insert(i, key)
        self.values.insert(i, value)

    def __getitem__(self, key):
        i = bisect.bisect_left(self.keys, key)
        if i < len(self.keys) and self.keys[i] == key:
            return self.values[i]
        raise KeyError(key)

    def __len__(self):
        return len(self.keys)


def count_with_unsorted(tokens):
    m = UnsortedTableMap()
    for token in tokens:
        try:
            m[token] += 1
        except KeyError:
            m[token] = 1
    return len(m)


def count_with_sorted(tokens):
    m = SortedTableMap()
    for token in tokens:
        try:
            m[token] += 1
        except KeyError:
            m[token] = 1
    return len(m)


def count_with_dict(tokens):
    freq = {}
    for token in tokens:
        freq[token] = freq.get(token, 0) + 1
    return len(freq)


print(f"{'implementation':>18} {'time':>11} {'distinct':>9}")
for name, fn in (("unsorted list", count_with_unsorted), ("sorted list", count_with_sorted), ("dict", count_with_dict)):
    t = timed(lambda: fn(document), repeat=1)
    print(f"{name:>18} {t*1e3:8.1f} ms {fn(document):9,}")

print("\n== the seven dictionary operations (TADM p. 76 asks for this table)")
n = 20_000
keys = rng.sample(range(1_000_000), n)
probes = rng.sample(range(1_000_000), 2_000)

unsorted_keys = list(keys)
sorted_keys = sorted(keys)
dict_map = {k: k for k in keys}
rng.shuffle(unsorted_keys)
sorted_keys_for_bisect = sorted(keys)


def search_unsorted(k):
    for x in unsorted_keys:
        if x == k:
            return True
    return False


def search_sorted(k):
    i = bisect.bisect_left(sorted_keys_for_bisect, k)
    return i < len(sorted_keys_for_bisect) and sorted_keys_for_bisect[i] == k


def search_dict(k):
    return k in dict_map


print(f"{'operation':>22} {'unsorted list':>16} {'sorted list':>14} {'dict':>9}")
t_uns = timed(lambda: sum(1 for k in probes if search_unsorted(k)), repeat=1) / len(probes) * 1e9
t_srt = timed(lambda: sum(1 for k in probes if search_sorted(k)), repeat=1) / len(probes) * 1e9
t_dct = timed(lambda: sum(1 for k in probes if search_dict(k)), repeat=1) / len(probes) * 1e9
print(f"{'search (by key)':>22} {t_uns:12.0f} ns {t_srt:10.0f} ns {t_dct:6.0f} ns")

insert_keys = rng.sample(range(1_000_000), 2_000)

# each container is built before the clock starts, so only the inserts are timed
container = list(keys)
t0 = time.perf_counter()
for k in insert_keys:
    container.append(k)
t1 = (time.perf_counter() - t0) / len(insert_keys) * 1e9

container = list(sorted_keys_for_bisect)
t0 = time.perf_counter()
for k in insert_keys:
    bisect.insort(container, k)
t2 = (time.perf_counter() - t0) / len(insert_keys) * 1e9

container = dict(dict_map)
t0 = time.perf_counter()
for k in insert_keys:
    container[k] = k
t3 = (time.perf_counter() - t0) / len(insert_keys) * 1e9
print(f"{'insert':>22} {t1:12.0f} ns {t2:10.0f} ns {t3:6.0f} ns")

print("\n== the operations a hash table cannot do at all")
sys.setrecursionlimit(10_000)
big_sorted = sorted(rng.randrange(10**9) for _ in range(n))


def minimum():
    return big_sorted[0]


def maximum():
    return big_sorted[-1]


def successor(k):
    i = bisect.bisect_right(big_sorted, k)
    return big_sorted[i] if i < len(big_sorted) else None


def predecessor(k):
    i = bisect.bisect_left(big_sorted, k) - 1
    return big_sorted[i] if i >= 0 else None


print(f"{'operation':>22} {'sorted list':>14} {'dict':>22}")
for name, fn in (("min", minimum), ("max", maximum)):
    t = timed(fn, repeat=3) / 1 * 1e9
    print(f"{name:>22} {t:11.0f} ns {'not defined':>22}")
for name, fn in (("successor (bisect)", lambda: successor(5 * 10**8)), ("predecessor (bisect)", lambda: predecessor(5 * 10**8))):
    t = timed(fn, repeat=3) * 1e9
    print(f"{name:>22} {t:11.0f} ns {'no order to use':>22}")

print("\n== binary search counts comparisons, linear search counts n/2")
def bisect_comparisons(haystack, needle):
    lo, hi, c = 0, len(haystack), 0
    while lo < hi:
        mid = (lo + hi) // 2
        c += 1
        if haystack[mid] < needle:
            lo = mid + 1
        else:
            hi = mid
    return c


for size in (1_000, 1_000_000):
    haystack = list(range(size))
    worst = max(bisect_comparisons(haystack, k) for k in rng.sample(range(size), 200))
    print(f"   n={size:8,}: worst binary search {worst:2} comparisons, floor(log2 n)+1 = {size.bit_length()}, linear average ~{size//2:,}")

print("\n== memory: the same 100,000 items")
items = [(f"key{i}", i) for i in range(100_000)]
tracemalloc.start()
as_dict = dict(items)
peak_dict = tracemalloc.get_traced_memory()[1]
tracemalloc.stop()
tracemalloc.start()
as_list = [list(item) for item in items]
peak_list = tracemalloc.get_traced_memory()[1]
tracemalloc.stop()
print(f"   dict: {peak_dict/1e6:6.2f} MB ({peak_dict/len(items):.1f} B per item)")
print(f"   list of pairs: {peak_list/1e6:6.2f} MB ({peak_list/len(items):.1f} B per item)")
