"""Tries, compressed tries and suffix arrays: preprocessing the text instead of the pattern."""

import bisect
import gc
import random
import string
import time
import tracemalloc


def timed(fn, repeats=1):
    best = float("inf")
    for _ in range(repeats):
        t0 = time.perf_counter()
        fn()
        best = min(best, time.perf_counter() - t0)
    return best


rng = random.Random(43)

SYL = ["ka", "lo", "mi", "ne", "ru", "sa", "to", "ve", "zi", "an", "be", "cu",
       "da", "fi", "go", "hu", "ja", "ke", "lex", "mor", "nus", "pan", "qui",
       "ros", "tel", "um", "vin", "wex", "yor", "zul"]


def make_word():
    return "".join(rng.choice(SYL) for _ in range(rng.randint(2, 5)))


WORDS = sorted({make_word() for _ in range(400_000)})[:200_000]
print(f"== vocabulary: {len(WORDS):,} words, {sum(map(len, WORDS)):,} characters")


class TrieNode:
    __slots__ = ("children", "terminal")

    def __init__(self):
        self.children = {}
        self.terminal = False


class Trie:
    def __init__(self):
        self.root = TrieNode()
        self.nodes = 0
        self.depth_sum = 0

    def insert(self, word):
        node = self.root
        self.nodes += 1
        for ch in word:
            nxt = node.children.get(ch)
            if nxt is None:
                nxt = TrieNode()
                node.children[ch] = nxt
                self.nodes += 1
            node = nxt
        node.terminal = True

    def search(self, word):
        node = self.root
        for ch in word:
            node = node.children.get(ch)
            if node is None:
                return False
        return node.terminal

    def prefixes(self, prefix):
        """every stored word that starts with prefix: O(|prefix| + s) node visits."""
        node = self.root
        for ch in prefix:
            node = node.children.get(ch)
            if node is None:
                return []
        out = []
        stack = [(node, prefix)]
        while stack:
            n, acc = stack.pop()
            if n.terminal:
                out.append(acc)
            for ch, child in n.children.items():
                stack.append((child, acc + ch))
        return out

    def redundant_nodes(self):
        """internal nodes with exactly one child and not the root: GTG's compression target."""
        count = 0
        stack = [self.root]
        while stack:
            n = stack.pop()
            if n is not self.root and len(n.children) == 1 and not n.terminal:
                count += 1
            stack.extend(n.children.values())
        return count


print("\n== building the same 200,000 words as a trie and as a dict")
tracemalloc.start()
trie = Trie()
t_build = time.perf_counter()
for w in WORDS:
    trie.insert(w)
t_build = time.perf_counter() - t_build
_, trie_peak = tracemalloc.get_traced_memory()
tracemalloc.stop()

gc.collect()
tracemalloc.start()
t_dict_build = time.perf_counter()
wordset = set(WORDS)
t_dict_build = time.perf_counter() - t_dict_build
_, dict_peak = tracemalloc.get_traced_memory()
tracemalloc.stop()

print(f"   trie: {trie.nodes:,} nodes, build {t_build*1e3:7.1f} ms, {trie_peak/1e6:6.1f} MB allocated")
print(f"   set:  {len(wordset):,} keys,  build {t_dict_build*1e3:7.1f} ms, {dict_peak/1e6:6.1f} MB allocated")
print(f"   trie nodes per word: {trie.nodes/len(WORDS):.2f} (words average {sum(map(len, WORDS))/len(WORDS):.1f} characters)")
print(f"   shared-prefix saving: {sum(map(len, WORDS)) - trie.nodes:,} characters' worth of nodes "
      f"({100*(1 - trie.nodes/sum(map(len, WORDS))):.0f}% fewer nodes than characters)")

print("\n== exact search: 200,000 lookups, half present")
probes = WORDS[:100_000] + [make_word() + "x" for _ in range(100_000)]
hits_trie = sum(1 for w in probes if trie.search(w))
t_trie = timed(lambda: [trie.search(w) for w in probes], repeats=3)
hits_set = sum(1 for w in probes if w in wordset)
t_set = timed(lambda: [w in wordset for w in probes], repeats=3)
print(f"   trie {t_trie*1e3:7.1f} ms ({t_trie/len(probes)*1e9:5.0f} ns)  hits {hits_trie:,}")
print(f"   set  {t_set*1e3:7.1f} ms ({t_set/len(probes)*1e9:5.0f} ns)  hits {hits_set:,}  ({t_trie/t_set:.1f}x faster)")

print("\n== the query a comparison structure cannot do: every word with a given prefix")
prefixes = [w[:rng.randint(3, 6)] for w in rng.sample(WORDS, 200)]
n_results = sum(len(trie.prefixes(p)) for p in prefixes)
t_trie = timed(lambda: [trie.prefixes(p) for p in prefixes], repeats=3)
t_scan = timed(lambda: [[w for w in WORDS if w.startswith(p)] for p in prefixes], repeats=3)
print(f"   200 prefixes returning {n_results:,} words in total ({n_results//len(prefixes)} per prefix)")
print(f"   trie descent + subtree walk: {t_trie*1e3:8.2f} ms ({t_trie/len(prefixes)*1e6:6.0f} us per prefix)")
print(f"   scan every word with startswith: {t_scan*1e3:8.2f} ms ({t_scan/len(prefixes)*1e6:6.0f} us per prefix)")
print(f"   ratio: {t_scan/t_trie:.0f}x")

print("\n== compression: removing the single-child chains")
redundant = trie.redundant_nodes()
compressed_nodes = trie.nodes - redundant
print(f"   standard trie nodes:  {trie.nodes:,}")
print(f"   redundant nodes:      {redundant:,}")
print(f"   compressed trie nodes: {compressed_nodes:,} ({100*redundant/trie.nodes:.1f}% of nodes removed)")
print(f"   a compressed trie stores the same words with {100*compressed_nodes/trie.nodes:.1f}% of the nodes,")
print("   at the cost of edge labels that are slices of a reference string rather than single characters")

print("\n== suffix array on a 100,000-character text")
n = 100_000
text = "".join(rng.choice("acgt") for _ in range(n))


def suffix_array(s):
    """prefix doubling: O(n log^2 n) in Python, nobody's idea of the real thing."""
    n = len(s)
    sa = sorted(range(n), key=lambda i: s[i])
    rank = [0] * n
    r = 0
    for i in range(1, n):
        if s[sa[i]] != s[sa[i - 1]]:
            r += 1
        rank[sa[i]] = r
    k = 1
    while k < n and r < n - 1:
        sa.sort(key=lambda i: (rank[i], rank[i + k] if i + k < n else -1))
        new = [0] * n
        r = 0
        for i in range(1, n):
            a, b = sa[i - 1], sa[i]
            if (rank[a], rank[a + k] if a + k < n else -1) != (rank[b], rank[b + k] if b + k < n else -1):
                r += 1
            new[b] = r
        rank = new
        k *= 2
    return sa


t_sa = timed(lambda: suffix_array(text))
sa = suffix_array(text)
print(f"   suffix array of {n:,} characters built in {t_sa*1e3:.0f} ms ({n:,} suffixes sorted)")
ok_pairs = all(text[sa[i]:] <= text[sa[i + 1]:] for i in rng.sample(range(n - 1), 200))
print(f"   every sampled adjacent pair of suffixes in sorted order: {ok_pairs} "
      f"(first suffix {text[sa[0]:sa[0]+8]!r}, last {text[sa[-1]:sa[-1]+8]!r})")


def sa_count(s, sa, p):
    """number of suffixes of s starting with p, by two binary searches."""
    m = len(p)

    def cmp(i):
        return s[i:i + m]

    lo, hi = 0, len(sa)
    while lo < hi:
        mid = (lo + hi) // 2
        if cmp(sa[mid]) < p:
            lo = mid + 1
        else:
            hi = mid
    first = lo
    hi = len(sa)
    while lo < hi:
        mid = (lo + hi) // 2
        if cmp(sa[mid]) <= p:
            lo = mid + 1
        else:
            hi = mid
    return lo - first


def find_count(s, p):
    total, start = 0, 0
    while True:
        i = s.find(p, start)
        if i < 0:
            return total
        total += 1
        start = i + 1


patterns = ["".join(rng.choice("acgt") for _ in range(rng.randint(5, 12))) for _ in range(5_000)]
n_hits = sum(1 for p in patterns if sa_count(text, sa, p) > 0)
assert all((sa_count(text, sa, p) > 0) == (p in text) for p in patterns[:500])
t_sa_q = timed(lambda: [sa_count(text, sa, p) for p in patterns])
t_find_q = timed(lambda: [find_count(text, p) for p in patterns])
print(f"   5,000 patterns ({rng.randint(0,0)+n_hits:,} of them occur)")
print(f"   suffix array binary search: {t_sa_q*1e3:8.1f} ms ({t_sa_q/len(patterns)*1e6:6.1f} us per pattern)")
print(f"   str.find per pattern:       {t_find_q*1e3:8.1f} ms ({t_find_q/len(patterns)*1e6:6.1f} us per pattern)")
print(f"   ratio: the suffix array is {t_find_q/t_sa_q:.0f}x faster at {len(patterns):,} patterns, "
      f"after paying {t_sa*1e3:.0f} ms to build it")

print("\n== TADM's O(n^2) catch, as a number")
all_suffix_chars = n * (n + 1) // 2
print(f"   storing every suffix as its own string: {all_suffix_chars:,} characters ({all_suffix_chars/1e9:.1f} GB)")
print(f"   the suffix array: {n:,} integers ({n*8/1e6:.1f} MB) plus the original text ({n/1e6:.2f} MB)")
print(f"   ratio: the suffix strings are {all_suffix_chars/(n*8):,.0f}x the size of the integer array")

print("\n== inverted index: word -> documents")
DOCS = 2_000
vocab = WORDS[:5_000]
documents = [rng.sample(vocab, 100) for _ in range(DOCS)]
t_idx = time.perf_counter()
inverted = {}
for doc_id, doc in enumerate(documents):
    for w in doc:
        inverted.setdefault(w, []).append(doc_id)
t_idx = time.perf_counter() - t_idx
queries = rng.sample(list(inverted), 500)
t_idx_q = timed(lambda: [inverted[q] for q in queries], repeats=3)
t_scan_q = timed(lambda: [[i for i, d in enumerate(documents) if q in d] for q in queries], repeats=3)
print(f"   {DOCS:,} documents x 100 words: index built in {t_idx*1e3:.0f} ms, {len(inverted):,} distinct terms")
print(f"   500 term queries: index lookup {t_idx_q*1e6:7.0f} us, scan all documents {t_scan_q*1e3:8.1f} ms ({t_scan_q/t_idx_q:,.0f}x)")
avg_postings = sum(len(v) for v in inverted.values()) / len(inverted)
print(f"   average posting list length: {avg_postings:.1f} documents")
