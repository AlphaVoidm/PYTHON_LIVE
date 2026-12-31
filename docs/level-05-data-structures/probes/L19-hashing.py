"""Hash functions, collisions, and two collision-resolution schemes."""

import random
import string
import subprocess
import sys
import time


def timed(fn, repeat=3):
    best = float("inf")
    for _ in range(repeat):
        t0 = time.perf_counter()
        fn()
        best = min(best, time.perf_counter() - t0)
    return best


rng = random.Random(17)
WORDS = ["".join(rng.choices(string.ascii_lowercase, k=8)) for _ in range(20_000)]

print("== hash codes for strings: three schemes and the built-in")
MASK32 = (1 << 32) - 1


def hash_sum(text):
    return sum(ord(c) for c in text) & MASK32


def hash_polynomial(text, base=31):
    h = 0
    for c in text:
        h = (h * base + ord(c)) & MASK32
    return h


def hash_cyclic(text, shift=5):
    h = 0
    for c in text:
        h = ((h << shift) & MASK32) | (h >> (32 - shift))
        h = (h + ord(c)) & MASK32
    return h


def bucket_stats(hashes, buckets):
    counts = {}
    for h in hashes:
        b = h % buckets
        counts[b] = counts.get(b, 0) + 1
    used = len(counts)
    worst = max(counts.values())
    return used, worst, len(hashes) - used


BUCKETS = 4_096
print(f"   {len(WORDS):,} random 8-letter words into {BUCKETS:,} buckets")
print(f"{'hash':>26} {'buckets used':>13} {'worst bucket':>13} {'empty buckets':>14}")
for name, fn in (
    ("sum of ordinals (base 1)", hash_sum),
    ("polynomial base 31", hash_polynomial),
    ("polynomial base 37", lambda w: hash_polynomial(w, 37)),
    ("cyclic shift, 5 bits", hash_cyclic),
    ("Python's hash()", hash),
):
    hashes = [fn(w) for w in WORDS]
    used, worst, empty = bucket_stats(hashes, BUCKETS)
    print(f"{name:>26} {used:13,} {worst:13,} {empty:14,}")

print("\n== GTG's Table 10.1 experiment: collision count against shift amount")
print(f"{'shift':>6} {'buckets used':>13} {'distinct hashes':>16}")
for shift in range(0, 14):
    hashes = [hash_cyclic(w, shift) if shift else hash_sum(w) for w in WORDS]
    print(f"{shift:6} {len(set(h % BUCKETS for h in hashes)):13,} {len(set(hashes)):16,}")

print("\n== anagrams: the sum of ordinals cannot tell them apart")
for pair in (("stop", "pots"), ("listen", "silent"), ("triangle", "integral")):
    print(f"   {pair[0]!r:10} {pair[1]!r:10} sum: {hash_sum(pair[0]):6} vs {hash_sum(pair[1]):6} | "
          f"poly31: {hash_polynomial(pair[0]):11} vs {hash_polynomial(pair[1]):11}")

print("\n== the built-in hash is not a stable number between processes")
code = "print(hash('key'), hash('key'))"
outs = [subprocess.run([sys.executable, "-c", code], capture_output=True, text=True).stdout.strip()
        for _ in range(2)]
print(f"   process 1: {outs[0]}")
print(f"   process 2: {outs[1]}")
print(f"   equal across processes: {outs[0] == outs[1]}")
print(f"   hash(-1) = {hash(-1)} (Python reserves -1 as an error marker)")
print(f"   hash(2**61 - 1) = {hash(2**61 - 1)}")


class ChainedTable:
    def __init__(self, capacity):
        self.table = [[] for _ in range(capacity)]
        self.capacity = capacity
        self.size = 0
        self.probes = 0

    def _bucket(self, key):
        return hash(key) % self.capacity

    def __setitem__(self, key, value):
        bucket = self.table[self._bucket(key)]
        for i, (k, _) in enumerate(bucket):
            self.probes += 1
            if k == key:
                bucket[i] = (key, value)
                return
        self.probes += 1
        bucket.append((key, value))
        self.size += 1

    def __getitem__(self, key):
        for k, v in self.table[self._bucket(key)]:
            self.probes += 1
            if k == key:
                return v
        raise KeyError(key)


class LinearProbeTable:
    def __init__(self, capacity):
        self.table = [None] * capacity
        self.capacity = capacity
        self.size = 0
        self.probes = 0

    def __setitem__(self, key, value):
        i = hash(key) % self.capacity
        while self.table[i] is not None:
            self.probes += 1
            if self.table[i][0] == key:
                self.table[i] = (key, value)
                return
            i = (i + 1) % self.capacity
        self.probes += 1
        self.table[i] = (key, value)
        self.size += 1

    def __getitem__(self, key):
        i = hash(key) % self.capacity
        while self.table[i] is not None:
            self.probes += 1
            if self.table[i][0] == key:
                return self.table[i][1]
            i = (i + 1) % self.capacity
        raise KeyError(key)


print("\n== separate chaining versus linear probing, by load factor")
n = 20_000
keys = rng.sample(range(10_000_000), n)
print(f"{'lambda':>7} {'chained probes':>15} {'linear probes':>14} {'chained ms':>11} {'linear ms':>10}")
for lam in (0.25, 0.5, 0.75, 0.9, 0.99):
    capacity = max(1, int(round(n / lam)))
    chain = ChainedTable(capacity)
    linear = LinearProbeTable(capacity)
    t_chain = timed(lambda: [chain.__setitem__(k, k) for k in keys], repeat=1)
    t_linear = timed(lambda: [linear.__setitem__(k, k) for k in keys], repeat=1)
    chain.probes = 0
    linear.probes = 0
    for k in keys:
        chain[k]
        linear[k]
    chain_per = chain.probes / n
    linear_per = linear.probes / n
    print(f"{n/capacity:7.2f} {chain_per:15.2f} {linear_per:14.2f} {t_chain*1e3:8.1f} {t_linear*1e3:8.1f}")

print("\n== an adversarial key set: every key in one bucket")
class FixedHash(str):
    """a string subclass whose hash is constant, so all keys collide."""
    def __hash__(self):
        return 0


bad = [FixedHash(f"k{i}") for i in range(2_000)]
chain = ChainedTable(4_096)
t_chain = timed(lambda: [chain.__setitem__(k, i) for i, k in enumerate(bad)], repeat=1)
chain.probes = 0
t_lookup_chain = timed(lambda: [chain[k] for k in bad], repeat=1)
print(f"   chaining: {t_chain*1e3:7.1f} ms to insert 2,000 colliding keys, {chain.probes/len(bad):.0f} probes per lookup")
print(f"             lookups {t_lookup_chain*1e3:7.1f} ms for 2,000 keys")

linear = LinearProbeTable(4_096)
t_linear = timed(lambda: [linear.__setitem__(k, i) for i, k in enumerate(bad)], repeat=1)
linear.probes = 0
t_lookup_linear = timed(lambda: [linear[k] for k in bad], repeat=1)
print(f"   linear:   {t_linear*1e3:7.1f} ms to insert the same keys, {linear.probes/len(bad):.0f} probes per lookup")
print(f"             lookups {t_lookup_linear*1e3:7.1f} ms for 2,000 keys")

print("\n== dict resizes, visible in the timing")
size = []
d = {}
last = sys.getsizeof(d)
growth = []
for i in range(200_000):
    d[i] = i
    now = sys.getsizeof(d)
    if now != last:
        growth.append((i + 1, now))
        last = now
print(f"   capacity steps for 200,000 insertions: {len(growth)} resizes")
print("   first six:", [(n_items, f"{b/1024:.0f} KB") for n_items, b in growth[:6]])
print("   last:", [(n_items, f"{b / 1024 / 1024:.1f} MB") for n_items, b in growth[-2:]])

print("\n== insertion time per key is not flat")
buckets = [0] * 20
timings = []
d = {}
for i in range(200_000):
    t0 = time.perf_counter()
    d[i] = i
    dt = time.perf_counter() - t0
    timings.append(dt)
worst_i = max(range(len(timings)), key=timings.__getitem__)
mean = sum(timings) / len(timings)
print(f"   mean insert {mean*1e9:6.0f} ns, worst {timings[worst_i]*1e9:8.0f} ns at n={worst_i + 1} ({timings[worst_i]/mean:.0f}x)")
