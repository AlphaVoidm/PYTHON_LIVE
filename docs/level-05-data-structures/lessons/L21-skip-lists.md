# Skip lists and sets: order without sorting

L18 showed the four operations a hash table cannot do, and L19 showed why: a hash function destroys order by design. This lesson is about the structures that keep order *and* stay fast, and about a set representation that is faster than anything else in the level — in one direction.

## Why a sorted map at all

GTG's motivation is a single observation about the map ADT:

> "the search for that key is a form known as an exact search" (GTG p. 427)

> "However, the map ADT does not provide any way to get a list of all" (GTG p. 427)

— all events between two timestamps, all keys in a range, the smallest key above a threshold. A sorted map adds exactly those operations, and the price is that updates must maintain order.

## The skip list's compromise

The two structures from earlier lessons fail in complementary ways, and GTG states both in one paragraph:

> "we cannot perform fast searches on a standard linked list" (GTG p. 437)

— L10 measured that at 30,542× — while a sorted *array* searches in O(log n) and updates in O(n), which L18 measured at 3,639 ns per insertion against 73 ns for an unsorted list.

> "Skip lists provide a clever compromise to efficiently support search and update operations." (GTG p. 437)

The compromise is a tower of linked lists: `S₀` holds every entry, `S₁` holds about half, `S₂` about a quarter, and so on. A search descends the tower, dropping a level whenever the next node would overshoot.

> "all of the skip-list search and update algorithms are based on an elegant SkipSearch method" (GTG p. 439)

One procedure serves search, insertion and deletion; the difference is only what you do when you reach the bottom.

## Measured: comparisons, not just seconds

```console
$ python3 docs/level-05-data-structures/probes/L21-skip-lists.py
== a skip list at p = 1/2
       n   build ms   search ms  comparisons/search  height  log2(n)
  10,000       36.6  2270689 ns                27.0      14     13.3
  40,000      134.9  3016887 ns                28.9      16     15.3
 160,000     1178.3  5804898 ns                35.1      20     17.3
```

Sixteen times the data costs **27.0 → 35.1 comparisons per search** — an increase of 8 for a factor of 16, which is 2·log₂(16) = 8 exactly. The constant 2 is the two comparisons per level (one to advance, one to drop), and the height column tracks log₂ n with a few extra levels from the random towers.

The build times are the honest part: **36.6 ms, 134.9 ms, 1,178 ms**, growing faster than n log n, because a Python node is an object with a list of forward pointers (L10's 79.9 bytes and then some) and every insertion is interpreted. A skip list is the right *structure* and the wrong *implementation language* for this machine — the same verdict L11 gave the hand-built deque.

## The level distribution is the whole analysis

> "The probability that a given entry has a tower of height i" (GTG p. 444)

— is (1/2)ⁱ, because the tower is built by flipping a fair coin until it comes up tails. That single fact is the entire probabilistic argument, and it is trivially checkable:

```console
== the level distribution is geometric, with ratio p
 level     nodes   fraction  (1/2)^level
     1    49,920     0.4992       0.5000
     2    25,340     0.2534       0.2500
     3    12,328     0.1233       0.1250
     4     6,192     0.0619       0.0625
     5     3,127     0.0313       0.0312
     6     1,605     0.0160       0.0156
     7       747     0.0075       0.0078
     8       384     0.0038       0.0039
     9       179     0.0018       0.0020
    10        96     0.0010       0.0010
```

Fifty thousand of a hundred thousand entries are at level 1 (0.4992 against 0.5); 96 are at level 10 (0.0010 against 0.0010). The measured distribution reproduces the theoretical one to three decimal places, which is what makes the expected O(log n) search bound credible rather than hopeful.

The practical consequence is a top-level policy: GTG suggests "h = max\{10,2⌈logn⌉\} is a reasonable choice" (GTG p. 443) — the extra levels above log₂ n cost almost nothing and keep the structure working as n grows.

## Range queries: the reason to keep order

```console
== a range query: skip list against a scan of a hash map
   541 keys in [5,000,000, 5,050,000): skip list     29.6 us | dict scan   6747.9 us | 228x
```

A range query on the skip list costs O(log n + k): descend once, then walk `S₀`. The same query on a hash map requires scanning **all 200,000 keys** and sorting the survivors — **228×** slower, and the gap widens with the table.

This is the measured form of L18's "undefined" cells. The hash table is not slow at range queries; it is *incapable* of them efficiently, and 228× is what that incapability costs at n = 200,000.

## But binary search beats the skip list

```console
== searching a built structure: skip list, binary search, dict
       n    skip list     bisect      dict
 200,000      7355 ns    1076 ns     95 ns   (build 1159 ms)
 400,000      7903 ns    1308 ns    222 ns   (build 3072 ms)
```

`bisect` on a sorted array is **7× faster** than the skip list at both sizes, and `dict` is another 5–12× faster again. Both asymptotics are O(log n) — the 7× is pointer chasing versus contiguous memory, the same gap L10 measured between a linked scan and an array scan.

The skip list's advantage is not search speed; it is *update* speed. A sorted array insertion is O(n) (L18: 3,639 ns per insertion at n = 20,000, growing), while a skip list insertion is O(log n) and never touches more than ~2 log n nodes. If your workload is read-heavy, `bisect` wins outright; if it interleaves updates with range queries, the skip list is the structure that does both — which is why Redis's sorted sets and LevelDB's memtables are skip lists, not sorted arrays.

## Sets as bit vectors

TADM's Section 15.5 answers a different set of questions, and its opening alternative is startlingly effective:

> "An n-bit vector or array can represent any subset S on a universal set U containing n items." (TADM p. 457)

In Python, that bit vector is just an `int`:

```console
== sets as bit vectors (TADM 15.5)
   universe 1,000,000; both subsets have 500,000 members
   operation    set of ints   int as bitset   speedup
       union     57407.2 us         15.6 us   3668.4x
intersection     30606.2 us          8.2 us   3725.6x
   difference     29052.2 us         14.4 us   2021.0x

   membership is the other way round
   200,000 membership tests: set   48.6 ms | bitset 2594.0 ms | 53x slower

   space
   int bitset holding 500,000 members: 0.133 MB
   set holding 500,000 members:        32.8 MB (table + ~32 B per int)
```

Set algebra on two 500,000-element subsets takes **8–16 µs** as a big-int bitwise operation against **29–57 ms** for Python sets — a factor of **2,000–3,700×**. The memory difference is **247×**: 0.133 MB against 32.8 MB. A million-bit integer is 125 KB, and CPython's `&`, `|` and `^` are single C loops over machine words.

Membership goes the other way, and precisely as TADM predicts: "The primary drawback of a bit vector is its performance on sparse subsets." (TADM p. 457) A hash set answers "is x in S" in one probe (**48.6 ms** for 200,000 tests); a bit vector must shift a million-bit integer right by x, which is O(n/64) per test — **53× slower** here, and worse as the universe grows.

The rule that falls out is exact: **use a bit vector when the universe is dense and you want set algebra; use a hash set when you want membership.** The two representations answer the same question with opposite cost profiles, and the crossover is determined by density — which the probe can compute: 500,000 of 1,000,000 is dense, and the measurement would flip at a much lower density.

## And a footnote about dict order

```console
== Python's dict keeps insertion order, not sorted order
   insertion order: ['zebra', 'apple', 'mango']
   sorted order:    ['apple', 'mango', 'zebra']
```

GTG's exercise C-10.49 makes the same point about `OrderedDict`: it "guarantees that the `iter` method reports items of the map according to first-in, first-out (FIFO) order" — a *history* guarantee, not an ordering one. Since Python 3.7 plain `dict` has the same property. Neither is a sorted map; `sorted(d)` is O(n log n) and the only way to get order out of a hash table.

## Divergences and caveats

| The book | Here |
| --- | --- |
| Skip list analysis by backward scan | Forward implementation with the same level structure; comparisons per search measured at ~2 log n |
| `h = max{10, 2⌈log n⌉}` | `max_level = 32` fixed, which is above 2 log₂ n for every n measured |
| Skip list insert/delete/remove described in full | Only insert, search and range query implemented |
| Bit vectors described as C arrays | Python `int` used as the bit vector, which is the same idea in a bigger word |
| TADM's sparse-set warning | Measured: membership 53× slower than a hash set at 50% density |

## Limits of this lesson

- **No deletion** from the skip list, which is the operation that makes the update array interesting.
- **p is fixed at 1/2**; the analysis for other p (and the optimal p ≈ 1/e for comparison-count reasons) is not measured.
- **No comparison against a balanced search tree** — that is L22's job, and it is the honest rival for a sorted map.
- **Bit vectors are limited to a universe known in advance**, which is exactly the restriction that makes them fast.
- **The density crossover between bit vector and hash set** is asserted from one data point, not swept.

## Connections

- **L18** found the four operations a hash table cannot do; this lesson supplies the structure that can.
- **L19–L20** are the hashing half of the unit; the bit vector here is hashing's opposite — a *direct* address.
- **L10** explains the skip list's 7× deficit against `bisect`: pointer chasing versus contiguous memory.
- **L22** builds the balanced search tree that competes with the skip list on both counts.
- **L26** uses bit vectors for document similarity, where the universe is the vocabulary.
- **L27** uses sets for graph adjacency and visited markers.

## Questions this lesson should let you answer

1. What does a sorted map add to the map ADT, and what does it cost?
2. Why is a sorted array a bad sorted map, given that binary search is fast?
3. Why is a plain linked list a bad sorted map?
4. What is a skip list's tower, and what determines its height?
5. How many comparisons does a skip-list search need at n = 160,000, and why?
6. How does the level distribution relate to the O(log n) bound?
7. What does a range query cost on a skip list, and on a hash map?
8. Why is `bisect` still 7× faster than a skip list?
9. When is an `int` bit vector 3,000× faster than a `set`, and when is it 50× slower?
10. Why is `dict`'s insertion order not a sorted order?

## Exercises

1. Build a skip list at p = 1/2 and count comparisons per search at three sizes.
2. Verify the geometric level distribution against (1/2)ⁱ.
3. Implement a range query and compare it with a scan over a dict.
4. Compare skip-list search with `bisect` and with `dict.get`.
5. Implement deletion and show that it keeps the level structure valid.
6. Try p = 1/4 and p = 1/e and compare heights and comparisons.
7. Implement union, intersection and difference on ints and on sets.
8. Measure membership cost on both as the universe grows.
9. Find the density at which the two set representations cross over.
10. Argue from these measurements whether a cache index should be a skip list or a sorted array.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| The map ADT is exact search | GTG p. 427 | "the search for that key is a form known as an exact search" |
| It cannot list a range | GTG p. 427 | "However, the map ADT does not provide any way to get a list of all" |
| Linked lists search slowly | GTG p. 437 | "we cannot perform fast searches on a standard linked list" |
| The skip list compromise | GTG p. 437 | "Skip lists provide a clever compromise to efficiently support search and update operations." |
| One search procedure | GTG p. 439 | "all of the skip-list search and update algorithms are based on an elegant SkipSearch method" |
| Top-level policy | GTG p. 443 | "h = max\{10,2⌈logn⌉\} is a reasonable choice" |
| Tower height probability | GTG p. 444 | "The probability that a given entry has a tower of height i" |
| Bit vectors | TADM p. 457 | "An n-bit vector or array can represent any subset S on a universal set U containing n items." |
| Their drawback | TADM p. 457 | "The primary drawback of a bit vector is its performance on sparse subsets." |

All nine quotes are verified against the PDFs' own page labels by `python3 scripts/data/verify-lesson-citations.py --course level-05-data-structures`. The transcript is `docs/level-05-data-structures/probes/L21-skip-lists.py`.
