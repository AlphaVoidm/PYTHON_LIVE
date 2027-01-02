"""Eight problems from TADM's exercise set, each solved two ways, with the margin measured."""

import bisect
import heapq
import random
import time
from collections import Counter, deque


def timed(fn, repeats=3):
    best = float("inf")
    for _ in range(repeats):
        t0 = time.perf_counter()
        fn()
        best = min(best, time.perf_counter() - t0)
    return best


rng = random.Random(59)
results = []


def report(problem, a_name, a_time, b_name, b_time, note=""):
    winner = a_name if a_time < b_time else b_name
    ratio = max(a_time, b_time) / min(a_time, b_time)
    results.append((problem, a_name, a_time, b_name, b_time, winner, ratio, note))
    print(f"   {problem}: {a_name} {a_time*1e3:8.2f} ms | {b_name} {b_time*1e3:8.2f} ms "
          f"-> {winner} by {ratio:.1f}x {note}")


print("== 3-1 balanced parentheses: stack, or a counter?")
# a properly nested 400,000-character string, so every character must be examined
parts, depth = [], 0
for _ in range(400_000):
    if depth == 0 or rng.random() < 0.5:
        parts.append("(")
        depth += 1
    else:
        parts.append(")")
        depth -= 1
parts.extend(")" * depth)
S = "".join(parts)
BAD = "()" * 50_000 + ")" + "()" * 50_000      # one extra ')', exactly at index 100,000


def balanced_stack(s):
    st = []
    for i, ch in enumerate(s):
        if ch == "(":
            st.append(i)
        elif not st:
            return i
        else:
            st.pop()
    return -1 if not st else st[0]


def balanced_counter(s):
    depth = 0
    for ch in s:
        depth += 1 if ch == "(" else -1
        if depth < 0:
            return False
    return depth == 0


t_stack = timed(lambda: balanced_stack(S))
t_counter = timed(lambda: balanced_counter(S))
report("3-1 balanced parens", "stack", t_stack, "counter", t_counter)
print(f"      both accept the valid string; on a string with an extra ')' at index 100,000 the stack")
print(f"      reports index {balanced_stack(BAD):,} while the counter only says {balanced_counter(BAD)}")

print("\n== 3-4 a stack with findmin")
vals = [rng.randrange(1_000_000) for _ in range(200_000)]


class MinStack:
    def __init__(self):
        self.items = []
        self.mins = []

    def push(self, x):
        self.items.append(x)
        self.mins.append(x if not self.mins else min(x, self.mins[-1]))

    def findmin(self):
        return self.mins[-1]


def build_minstack():
    s = MinStack()
    for v in vals:
        s.push(v)
    return s


t_ms = timed(build_minstack)
ms = build_minstack()
plain = list(vals)
t_min_scan = timed(lambda: [min(plain) for _ in range(200)], repeats=1) / 200 * 1e6
t_min_o1 = timed(lambda: [ms.findmin() for _ in range(200)]) / 200 * 1e6
print(f"   build (push 200,000, keeping a parallel minimum stack): {t_ms*1e3:.1f} ms")
print(f"   findmin with the auxiliary stack: {t_min_o1:.3f} us per call")
print(f"   findmin by rescanning:            {t_min_scan:.1f} us per call ({t_min_scan/t_min_o1:.0f}x)")

print("\n== 3-10 anagrams and anagram classes")
pairs = []
for _ in range(20_000):
    w = "".join(rng.choice("abcdefgh") for _ in range(8))
    sh = list(w)
    rng.shuffle(sh)
    pairs.append((w, "".join(sh), w))


def anagram_sorted(p):
    return sorted(p[0]) == sorted(p[1])


def anagram_count(p):
    c = [0] * 8
    for ch in p[0]:
        c[ord(ch) - 97] += 1
    for ch in p[1]:
        c[ord(ch) - 97] -= 1
    return not any(c)


t_sorted = timed(lambda: [anagram_sorted(p) for p in pairs])
t_count = timed(lambda: [anagram_count(p) for p in pairs])
report("3-10 anagram test", "sort both", t_sorted, "count array", t_count)
print(f"      per pair: {t_sorted/len(pairs)*1e6:.2f} us vs {t_count/len(pairs)*1e6:.2f} us over {len(pairs):,} pairs")

vocab = ["".join(rng.choice("abcdefgh") for _ in range(rng.randint(4, 9))) for _ in range(100_000)]


def group_sorted(words):
    d = {}
    for w in words:
        d.setdefault("".join(sorted(w)), []).append(w)
    return len(d)


def group_count(words):
    d = {}
    for w in words:
        c = [0] * 26
        for ch in w:
            c[ord(ch) - 97] += 1
        d.setdefault(tuple(c), []).append(w)
    return len(d)


t_g1 = timed(lambda: group_sorted(vocab))
t_g2 = timed(lambda: group_count(vocab))
report("3-10 anagram classes", "sorted key", t_g1, "count key", t_g2)

print("\n== 3-11 an O(1) worst-case dictionary on the universe 1..n")
N = 1_000_000
present = rng.sample(range(N), 500_000)


def build_direct():
    table = bytearray(N)
    for k in present:
        table[k] = 1
    return table


def build_set():
    s = set()
    for k in present:
        s.add(k)
    return s


t_direct = timed(build_direct)
t_set = timed(build_set)
table, hashset = build_direct(), build_set()
probes = [rng.randrange(N) for _ in range(1_000_000)]
t_direct_q = timed(lambda: [table[k] for k in probes])
t_set_q = timed(lambda: [k in hashset for k in probes])
report("3-11 member test", "bytearray", t_direct_q, "set", t_set_q)
print(f"      builds: bytearray {t_direct*1e3:.1f} ms vs set {t_set*1e3:.1f} ms; "
      f"the bytearray is a flat {N/1e6:.0f} MB whatever the occupancy")
print(f"      the bytearray is O(1) worst case; the set is O(1) expected and needs {len(hashset):,} entries of space")

print("\n== 3-22 running median of a stream")
stream = [rng.randrange(1_000_000) for _ in range(100_000)]


class TwoHeaps:
    def __init__(self):
        self.lo, self.hi = [], []

    def add(self, x):
        heapq.heappush(self.lo, -x)
        heapq.heappush(self.hi, -heapq.heappop(self.lo))
        if len(self.hi) > len(self.lo):
            heapq.heappush(self.lo, -heapq.heappop(self.hi))

    def median(self):
        return -self.lo[0] if len(self.lo) > len(self.hi) else (-self.lo[0] + self.hi[0]) / 2


def run_heaps():
    h = TwoHeaps()
    out = []
    for i, x in enumerate(stream):
        h.add(x)
        if i % 10 == 0:
            out.append(h.median())
    return out


def run_sorted_list():
    lst = []
    out = []
    for i, x in enumerate(stream):
        bisect.insort(lst, x)
        if i % 10 == 0:
            n = len(lst)
            out.append(lst[n // 2] if n % 2 else (lst[n // 2 - 1] + lst[n // 2]) / 2)
    return out


def run_sort_on_demand(values):
    out = []
    seen = []
    for i, x in enumerate(values):
        seen.append(x)
        if i % 10 == 0:
            s = sorted(seen)
            n = len(s)
            out.append(s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2)
    return out


t_heaps = timed(run_heaps)
t_insort = timed(run_sorted_list)
t_ondemand = timed(lambda: run_sort_on_demand(stream[:12_500]), repeats=1)
assert run_heaps() == run_sorted_list() == run_sort_on_demand(stream)
report("3-22 running median", "two heaps", t_heaps, "insort list", t_insort)
print(f"      sorting on demand on the first 12,500 items: {t_ondemand*1e3:8.1f} ms, "
      f"({t_ondemand/t_heaps:.0f}x the two-heap version on the full 100,000)");
print(f"      all three produce identical medians for all 10,000 queries")

print("\n== 3-23 printing every string with a given prefix")
WORDS = sorted({''.join(rng.choice("abcdefgh") for _ in range(rng.randint(3, 10))) for _ in range(200_000)})[:120_000]
prefixes = [w[:rng.randint(2, 5)] for w in rng.sample(WORDS, 100)]


def by_bisect(prefix):
    lo = bisect.bisect_left(WORDS, prefix)
    out = []
    i = lo
    while i < len(WORDS) and WORDS[i].startswith(prefix):
        out.append(WORDS[i])
        i += 1
    return out


def by_scan(prefix):
    return [w for w in WORDS if w.startswith(prefix)]


t_bis = timed(lambda: [by_bisect(p) for p in prefixes])
t_scan = timed(lambda: [by_scan(p) for p in prefixes])
assert all(by_bisect(p) == by_scan(p) for p in prefixes)
report("3-23 prefix print", "sorted + bisect", t_bis, "linear scan", t_scan)

print("\n== 3-24 testing k-uniqueness (k = 50)")
n = 400_000
arr = [rng.randrange(1_000_000_000) for _ in range(n)]
for i in range(100, n, 100):
    arr[i] = arr[i - 99]                       # duplicates exactly 99 apart: still 50-unique


def kunique_dict(a, k):
    last = {}
    for i, x in enumerate(a):
        j = last.get(x)
        if j is not None and i - j <= k:
            return False
        last[x] = i
    return True


def kunique_window(a, k):
    window = set()
    for i, x in enumerate(a):
        if x in window:
            return False
        window.add(x)
        if i >= k:
            window.discard(a[i - k])
    return True


def kunique_naive(a, k):
    for i in range(len(a)):
        for j in range(i + 1, min(i + k + 1, len(a))):
            if a[i] == a[j]:
                return False
    return True


t_d = timed(lambda: kunique_dict(arr, 50))
t_w = timed(lambda: kunique_window(arr, 50))
t_n = timed(lambda: kunique_naive(arr[:40_000], 50), repeats=1)
assert kunique_dict(arr, 50) == kunique_window(arr, 50) == kunique_naive(arr[:40_000], 50)
report("3-24 k-unique", "dict of last positions", t_d, "sliding window set", t_w)
scaled = t_d * 40_000 / n
print(f"      naive O(nk) scan on the first 40,000 elements: {t_n*1e3:8.1f} ms, against "
      f"{scaled*1e3:.1f} ms for the dict version on the same slice ({t_n/scaled:.0f}x)")

print("\n== 3-25 best-fit bin packing")
items = [rng.random() for _ in range(20_000)]


def best_fit_scan(weights):
    bins = []
    for w in weights:
        best, best_i = 1.0, -1
        for i, free in enumerate(bins):
            if free >= w and free < best:
                best, best_i = free, i
        if best_i < 0:
            bins.append(1.0 - w)
        else:
            bins[best_i] = best - w
    return bins


def best_fit_sorted(weights):
    free = []                                  # kept sorted
    for w in weights:
        i = bisect.bisect_left(free, w)
        if i == len(free):
            bisect.insort(free, 1.0 - w)
        else:
            f = free.pop(i)
            bisect.insort(free, f - w)
    return free


t_b1 = timed(lambda: best_fit_scan(items), repeats=1)
t_b2 = timed(lambda: best_fit_sorted(items), repeats=1)
assert len(best_fit_scan(items)) == len(best_fit_sorted(items))
report("3-25 best-fit packing", "linear scan of bins", t_b1, "sorted free space", t_b2,
       f"({len(best_fit_sorted(items))} bins both ways, identical count)")

print("\n== the decision map this lesson is about")
print(f"   {'problem':>22} {'A':>20} {'B':>20} {'winner':>20} {'margin':>8}")
for problem, a_name, a_time, b_name, b_time, winner, ratio, note in results:
    print(f"   {problem:>22} {a_name:>20} {b_name:>20} {winner:>20} {ratio:7.1f}x")
