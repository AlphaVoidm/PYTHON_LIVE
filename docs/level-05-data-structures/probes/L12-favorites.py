"""Favourites lists: sorted order versus move-to-front, both measured on node hops."""

import heapq
import random
import time


def timed(fn, repeat=3):
    best = float("inf")
    for _ in range(repeat):
        t0 = time.perf_counter()
        fn()
        best = min(best, time.perf_counter() - t0)
    return best


class _Node:
    __slots__ = ("key", "count", "prev", "next")

    def __init__(self, key, count=1):
        self.key = key
        self.count = count
        self.prev = None
        self.next = None


class FavoritesBase:
    """doubly linked list with sentinels, plus a hop counter."""

    def __init__(self):
        self.header = _Node(None)
        self.trailer = _Node(None)
        self.header.next = self.trailer
        self.trailer.prev = self.header
        self.size = 0
        self.hops = 0

    def _unlink(self, node):
        node.prev.next = node.next
        node.next.prev = node.prev
        self.size -= 1

    def _insert_before(self, node, succ):
        pred = succ.prev
        node.next = succ
        node.prev = pred
        pred.next = node
        succ.prev = node
        self.size += 1

    def _find(self, key):
        walk = self.header.next
        hops = 0
        while walk is not self.trailer:
            hops += 1
            if walk.key == key:
                self.hops += hops
                return walk
            walk = walk.next
        self.hops += hops
        return None

    def keys(self):
        walk = self.header.next
        while walk is not self.trailer:
            yield walk.key
            walk = walk.next


class MoveToFront(FavoritesBase):
    def access(self, key):
        node = self._find(key)
        if node is None:
            self._insert_before(_Node(key), self.header.next)
        else:
            node.count += 1
            if node.prev is not self.header:
                self._unlink(node)
                self._insert_before(node, self.header.next)

    def top(self, k):
        """the book's O(kn) version: k scans over a copy."""
        temp = [(node.count, node.key) for node in self._nodes()]
        result = []
        for _ in range(k):
            best = max(range(len(temp)), key=lambda i: temp[i][0])
            result.append(temp.pop(best))
        return result

    def _nodes(self):
        walk = self.header.next
        while walk is not self.trailer:
            yield walk
            walk = walk.next


class SortedByCount(FavoritesBase):
    def access(self, key):
        node = self._find(key)
        if node is None:
            node = _Node(key)
            walk = self.header.next
            while walk is not self.trailer:
                self.hops += 1
                if walk.count <= 1:
                    break
                walk = walk.next
            self._insert_before(node, walk)
            return
        node.count += 1
        self._unlink(node)
        walk = self.header.next
        while walk is not self.trailer:
            self.hops += 1
            if walk.count < node.count:
                break
            walk = walk.next
        self._insert_before(node, walk)

    def top(self, k):
        node = self.header.next
        out = []
        for _ in range(k):
            out.append((node.count, node.key))
            node = node.next
        return out


def zipf_samples(n_keys, n_accesses, s=1.2, seed=3):
    rng = random.Random(seed)
    weights = [1.0 / (r + 1) ** s for r in range(n_keys)]
    return rng.choices(range(n_keys), weights=weights, k=n_accesses)


def uniform_samples(n_keys, n_accesses, seed=3):
    rng = random.Random(seed)
    return [rng.randrange(n_keys) for _ in range(n_accesses)]


def run(cls, samples):
    fav = cls()
    for key in samples:
        fav.access(key)
    return fav


print("== the workload decides, not the data structure")
print(f"{'workload':>22} {'model':>15} {'time':>11} {'hops':>12} {'hops/access':>12}")
for name, samples in (
    ("zipf s=1.2, 500 keys", zipf_samples(500, 20_000)),
    ("uniform, 500 keys", uniform_samples(500, 20_000)),
):
    for cls, label in ((MoveToFront, "move-to-front"), (SortedByCount, "sorted by count")):
        t = timed(lambda: run(cls, samples), repeat=1)
        fav = run(cls, samples)
        print(f"{name:>22} {label:>15} {t*1e3:8.1f} ms {fav.hops:10,} {fav.hops/len(samples):11.1f}")

print("\n== where the popular items end up (zipf, 500 keys, 20,000 accesses)")
fav = run(MoveToFront, zipf_samples(500, 20_000))
order = list(fav.keys())
print("   first ten keys by recency:", order[:10])
print("   distinct keys seen:", len(order))
fav_sorted = run(SortedByCount, zipf_samples(500, 20_000))
print("   sorted list, top five:", fav_sorted.top(5))

print("\n== locality: the same top five keys, repeatedly")
rng = random.Random(11)
hot = [rng.choice("ABCDE") for _ in range(20_000)]
for cls, label in ((MoveToFront, "move-to-front"), (SortedByCount, "sorted by count")):
    t = timed(lambda: run(cls, hot), repeat=3)
    fav = run(cls, hot)
    print(f"   {label:>15}: {t*1e3:7.2f} ms, {fav.hops:8,} hops, {fav.hops/len(hot):5.1f} per access")

print("\n== top(10) on a 500-entry favourites list")
mtf = run(MoveToFront, zipf_samples(500, 20_000))
srt = run(SortedByCount, zipf_samples(500, 20_000))
t_mtf = timed(lambda: mtf.top(10), repeat=3)
t_srt = timed(lambda: srt.top(10), repeat=3)
print(f"   move-to-front  top(10): {t_mtf*1e6:8.1f} us  (k scans of n entries)")
print(f"   sorted by count top(10): {t_srt*1e6:8.1f} us  (one walk of k entries)")
print(f"   ratio: {t_mtf/t_srt:.0f}x")

print("\n== the version you would actually write")
def dict_version(samples):
    counts = {}
    for key in samples:
        counts[key] = counts.get(key, 0) + 1
    return heapq.nlargest(10, counts.items(), key=lambda kv: kv[1])


samples = zipf_samples(500, 20_000)
t_mtf = timed(lambda: run(MoveToFront, samples), repeat=3)
t_dict = timed(lambda: dict_version(samples), repeat=3)
print(f"   move-to-front list: {t_mtf*1e3:7.2f} ms")
print(f"   dict + nlargest:    {t_dict*1e3:7.3f} ms  ({t_mtf/t_dict:.0f}x faster)")
print(f"   dict version top ten: {dict_version(samples)[:5]}")
