"""Balls and bins, the birthday paradox, Bloom filters, and perfect hashing."""

import math
import random
import time


def timed(fn, repeat=3):
    best = float("inf")
    for _ in range(repeat):
        t0 = time.perf_counter()
        fn()
        best = min(best, time.perf_counter() - t0)
    return best


rng = random.Random(101)
BIG = (1 << 61) - 1


def mix(x):
    """a cheap deterministic integer hash with good avalanche."""
    x = (x ^ (x >> 30)) * 0xBF58476D1CE4E5B9 & BIG
    x = (x ^ (x >> 27)) * 0x94D049BB133111EB & BIG
    return x ^ (x >> 31)


print("== balls and bins: how full does the fullest bin get?")
print(f"{'n bins':>9} {'max load (3 trials)':>22} {'log n / log log n':>19} {'sqrt(2 n ln n)':>15}")
for n in (1_000, 10_000, 100_000, 1_000_000):
    trials = []
    for _ in range(3):
        seed = rng.randrange(1 << 30)
        counts = {}
        for k in range(n):
            b = mix(k + seed * n) % n
            counts[b] = counts.get(b, 0) + 1
        trials.append(max(counts.values()))
    predicted = math.log(n) / math.log(math.log(n))
    balls = math.sqrt(2 * n * math.log(n))
    print(f"{n:9,} {str(trials):>22} {predicted:19.1f} {balls:15.1f}")

print("\n== the coupon collector: tosses until every bin has a ball")
print(f"{'bins':>7} {'mean tosses (20 trials)':>24} {'n H_n = n ln n + 0.577n':>24}")
for n in (10, 100, 1_000, 10_000):
    trials = []
    for _ in range(20):
        filled = 0
        tosses = 0
        seen = set()
        while filled < n:
            tosses += 1
            b = rng.randrange(n)
            if b not in seen:
                seen.add(b)
                filled += 1
        trials.append(tosses)
    mean = sum(trials) / len(trials)
    harmonic = n * (math.log(n) + 0.5772)
    print(f"{n:7,} {mean:24.0f} {harmonic:24.0f}")

print("\n== the birthday paradox: how many keys before a collision?")
print(f"{'buckets':>10} {'first collision (10 trials)':>30} {'sqrt(pi m / 2)':>16}")
for m in (365, 10_000, 1_000_000):
    trials = []
    for _ in range(10):
        seen = set()
        k = 0
        while True:
            k += 1
            b = mix(rng.randrange(1 << 40)) % m
            if b in seen:
                trials.append(k)
                break
            seen.add(b)
    mean = sum(trials) / len(trials)
    print(f"{m:10,} {'mean %.0f (min %d, max %d)' % (mean, min(trials), max(trials)):>30} {math.sqrt(math.pi * m / 2):16.0f}")


class Bloom:
    def __init__(self, bits, k):
        self.bits = bytearray((bits + 7) // 8)
        self.nbits = bits
        self.k = k
        self.prime = 4294967311

    def _positions(self, x):
        h1 = mix(x) % self.prime
        h2 = (mix(x ^ 0x9E3779B97F4A7C15) | 1) % self.prime
        for i in range(self.k):
            yield (h1 + i * h2) % self.nbits

    def add(self, x):
        for p in self._positions(x):
            self.bits[p >> 3] |= 1 << (p & 7)

    def __contains__(self, x):
        for p in self._positions(x):
            if not self.bits[p >> 3] & (1 << (p & 7)):
                return False
        return True


print("\n== Bloom filters: false positives against the formula")
print("   theory: p = (1 - e^(-kn/m))^k, minimised at k = (m/n) ln 2")
print(f"{'bits/item':>10} {'k':>3} {'measured FP':>12} {'predicted FP':>13} {'bits set':>10}")
for ratio in (4, 8, 16):
    m = ratio * 2_000
    for k in range(1, 8):
        bloom = Bloom(m, k)
        members = [rng.randrange(1 << 40) for _ in range(2_000)]
        for x in members:
            bloom.add(x)
        false_pos = 0
        trials = 20_000
        for _ in range(trials):
            x = rng.randrange(1 << 40) | (1 << 50)
            if x in bloom:
                false_pos += 1
        predicted = (1 - math.exp(-k * 2_000 / m)) ** k
        bits_set = sum(bin(b).count("1") for b in bloom.bits)
        if k in (1, 2, 3, int(round(ratio * math.log(2))), 7):
            print(f"{ratio:10} {k:3} {false_pos/trials:12.4f} {predicted:13.4f} {bits_set:10,}")
    print()

print("== best k by experiment, against (m/n) ln 2")
for ratio in (4, 8, 16):
    m = ratio * 2_000
    best = None
    for k in range(1, 12):
        bloom = Bloom(m, k)
        members = [rng.randrange(1 << 40) for _ in range(2_000)]
        for x in members:
            bloom.add(x)
        trials = 10_000
        fp = sum(1 for _ in range(trials) if (rng.randrange(1 << 40) | (1 << 50)) in bloom)
        rate = fp / trials
        if best is None or rate < best[1]:
            best = (k, rate)
    print(f"   {ratio:2} bits per item: best k = {best[0]:2} (rate {best[1]:.4f}), formula says {ratio * math.log(2):.2f}")

print("\n== perfect hashing: two levels, linear space")
def perfect_hash(keys):
    """FKS: n first-level buckets, each with its own collision-free second level of l^2 slots."""
    n = len(keys)
    table = [[] for _ in range(n)]
    for k in keys:
        table[mix(k) % n].append(k)
    total_slots = n
    levels = []
    attempts = 0
    for bucket in table:
        l = len(bucket)
        slots = max(1, l * l)
        total_slots += slots
        while True:
            attempts += 1
            salt = rng.randrange(1, 1 << 30)
            seen = {}
            collision = False
            for k in bucket:
                pos = mix(k ^ salt) % slots
                if pos in seen:
                    collision = True
                    break
                seen[pos] = k
            if not collision:
                levels.append((slots, salt, seen))
                break
    return total_slots, levels, attempts


print(f"{'n':>7} {'total slots':>12} {'slots/n':>9} {'build ms':>10} {'salt trials':>12} {'all found':>10}")
for n in (1_000, 4_000, 16_000):
    keys = rng.sample(range(10**9), n)
    t0 = time.perf_counter()
    slots, levels, attempts = perfect_hash(keys)
    elapsed = (time.perf_counter() - t0) * 1e3
    found = sum(len(seen) for _, _, seen in levels)
    print(f"{n:7,} {slots:12,} {slots/n:9.2f} {elapsed:10.1f} {attempts:12,} {str(found == n):>10}")

print("\n== a randomised hash family defeats a fixed adversary")
class FixedHash(str):
    def __hash__(self):
        return 0


bad = [FixedHash(f"k{i}") for i in range(2_000)]
print(f"   keys that all collide under a fixed hash: {len(bad)}")


def spread(keys, salt):
    counts = {}
    for k in keys:
        b = mix(hash(str(k)) ^ salt) % 256
        counts[b] = counts.get(b, 0) + 1
    return max(counts.values()), len(counts)


for salt in (0, 1, 2):
    worst, used = spread(bad, salt)
    print(f"   with salt {salt}: {used:3} buckets used, fullest bucket {worst}")
