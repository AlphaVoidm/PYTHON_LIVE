# Hashing: the hash function decides everything

L18 ended with a `dict` performing a lookup in 167 ns and a sorted list in 472 ns, against 364,732 ns for a scan. This lesson is about how the 167 ns is possible, and why it can collapse to 364,732 ns — or worse — if the hash function is wrong.

> "Hash tables are a very practical way to maintain a dictionary." (TADM p. 93)

and the mechanism in one sentence: "They exploit the fact that looking an item up in an array takes constant time once you have its index." (TADM p. 93) A hash table does not search. It computes where the item must be.

## What a hash function must do

> "The goal of a hash function, h, is to map each key k to an integer in the range [0,N −1]" (GTG p. 411)

> "We say that a hash function is "good" if it maps the keys in our map so as to sufficiently minimize collisions." (GTG p. 411)

"Good" is a statistical property, which means it can be measured. The probe generates 20,000 random 8-letter words, hashes each with four schemes, and counts how the results distribute over 4,096 buckets:

```console
$ python3 docs/level-05-data-structures/probes/L19-hashing.py
== hash codes for strings: three schemes and the built-in
   20,000 random 8-letter words into 4,096 buckets
                      hash  buckets used  worst bucket  empty buckets
  sum of ordinals (base 1)           144           412         19,856
        polynomial base 31         4,060            14         15,940
        polynomial base 37         4,064            14         15,936
      cyclic shift, 5 bits         3,871            17         16,129
           Python's hash()         4,070            14         15,930
```

The sum-of-ordinals hash — the first thing anyone writes — uses **144 of 4,096 buckets** and puts **412 words in one bucket**. That is not a hash function; it is a very slow list. The polynomial hash uses 4,060 buckets with a worst case of 14, and Python's own `hash` is indistinguishable from it on this data (4,070 and 14).

The reason base-1 fails is structural, and the probe demonstrates it the way every textbook does:

```console
== anagrams: the sum of ordinals cannot tell them apart
   'stop'     'pots'     sum:    454 vs    454 | poly31:     3540994 vs     3446974
   'listen'   'silent'   sum:    655 vs    655 | poly31:  3192458695 vs  3392640085
   'triangle' 'integral' sum:    854 vs    854 | poly31:  1497762312 vs   570086828
```

Every anagram collides under the sum, because addition is commutative and the hash throws away position. The polynomial hash weights each character by its position, so `stop` and `pots` land 94,020 apart. The general rule: **a hash code must depend on every part of the key, and on where each part sits.**

## The shift amount is a tuning parameter

GTG reports an experiment on just over 230,000 English words, counting collisions for a 32-bit cyclic-shift hash at shift amounts 0 through 13, and finds shift 5 best with 190 collisions. The probe reproduces the shape of that table on its own 20,000-word vocabulary:

```console
== GTG's Table 10.1 experiment: collision count against shift amount
 shift  buckets used  distinct hashes
     0           144              144
     1         4,053            4,643
     2         4,071           19,585
     3         4,049           19,998
     4         3,914           20,000
     5         3,871           20,000
     6         4,029           19,999
     7         4,019           20,000
     8           807           19,920
     9         3,449           19,999
    10         2,033           19,993
    11           343           19,813
    12         3,920           20,000
    13         1,933           19,999
```

Shift 0 is the sum-of-ordinals hash (144 buckets). Shifts 4, 5, 7 and 12 give all 20,000 words distinct hash codes; shifts **8, 11 and 13 are catastrophic** — shift 11 uses only **343** buckets even though 19,813 of the 20,000 hashes are distinct.

That last row is the subtlety worth keeping. A hash code can be excellent — 19,813 distinct values — and still destroy the table, because the *compression* step (`h % 4096`) folds them onto 343 buckets. Good hash codes are necessary and not sufficient: the combination of code and modulus is what has to be well-distributed.

## Hashability is about immutability

> "only immutable data types are deemed hashable in Python" (GTG p. 415)

> "This restriction is meant to ensure that a particular object's hash code remains constant during that object's lifespan." (GTG p. 415)

If a key's hash changed after insertion, the table would look in the wrong bucket forever — L11's stale-position problem, but silent. That is why `list` and `dict` are unhashable while `tuple` and `frozenset` are not: the hashable versions are the ones that cannot be modified underneath the table.

Two details the probe confirms about CPython's implementation:

```console
== the built-in hash is not a stable number between processes
   process 1: 877301361469561032 877301361469561032
   process 2: 975731805964809477 975731805964809477
   equal across processes: False
   hash(-1) = -2 (Python reserves -1 as an error marker)
   hash(2**61 - 1) = 0
```

String hashes are **randomised per process** (unless `PYTHONHASHSEED` is set), which is a defence against exactly the adversarial input this lesson constructs below: an attacker who knows your hash function can precompute collisions. And `hash(-1) == -2` because CPython uses −1 internally as an error sentinel; `hash(2**61 - 1) == 0` because the modulus is a Mersenne prime and that value is a multiple of it.

## Two ways to resolve a collision

> "A simple and efficient way for dealing with collisions is to have each bucket A[j] store its own secondary container" (GTG p. 417)

That is **separate chaining**. The alternative is **open addressing**: "Open addressing maintains the hash table as a simple array of elements (not buckets)." (TADM p. 94) and "On each insertion, we check to see whether the desired cell is empty; if so, we insert the item there." (TADM p. 94) — and if it is not, probe onward.

The two schemes behave identically at low load and diverge violently at high load:

```console
== separate chaining versus linear probing, by load factor
 lambda  chained probes  linear probes  chained ms  linear ms
   0.25            1.12           1.17     18.4      6.3
   0.50            1.25           1.50     18.6      6.3
   0.75            1.38           2.49     12.2     14.5
   0.90            1.46           5.56     10.4     17.1
   0.99            1.49          43.60     11.3    109.0
```

Chaining goes from **1.12 to 1.49** probes per operation across the entire range — it barely notices the load factor, because a bucket with two items costs one extra comparison. Linear probing goes from **1.17 to 43.60**: at λ = 0.99 the average operation touches 44 cells, and the time goes from 6.3 ms to **109 ms**, a factor of 17.

This is exactly what GTG warns: "as the load factor λ grows beyond 0.5 and starts approaching 1, clusters of entries in the bucket array start to grow as well" (GTG p. 420), and "Experiments and average-case analyses suggest that we should maintain λ < 0.9 for hash tables with separate chaining." (GTG p. 420)

The lesson compresses to a sentence: chaining degrades **linearly and gracefully**, linear probing degrades **hyperbolically and then falls off a cliff**. Open addressing is faster in absolute terms at low load (6.3 ms against 18.4 ms — no bucket objects to allocate) and unusable near 1.

## The adversarial case

Both schemes have a worst case of Θ(n) per operation, and it is easy to construct:

```console
== an adversarial key set: every key in one bucket
   chaining:   125.6 ms to insert 2,000 colliding keys, 1000 probes per lookup
             lookups   109.6 ms for 2,000 keys
   linear:     200.2 ms to insert the same keys, 1000 probes per lookup
             lookups   235.6 ms for 2,000 keys
```

A `str` subclass whose `__hash__` returns 0 puts all 2,000 keys in one bucket. Chaining then does **1,000 probes per lookup** — half the list, exactly as a linear scan would. Linear probing does the same, because the cluster fills the probe sequence.

For chaining, "1,000 probes" means walking 1,000 nodes in a Python list: 110 ms for 2,000 lookups, which is L10's linked-list walk at 55 µs per lookup. The hash table has become the thing it was supposed to replace. This is why real implementations harden the hash function rather than trusting it: CPython randomises string hashes per process precisely so that a request body cannot be crafted to collide.

## Resizing, and the spike you can see

> "it is important that the load factor, λ = n/N, be kept below 1" (GTG p. 420)

Keeping λ bounded means the table must grow, and growth means rehashing every key:

```console
== dict resizes, visible in the timing
   capacity steps for 200,000 insertions: 17 resizes
   first six: [(1, '0 KB'), (6, '0 KB'), (11, '1 KB'), (22, '1 KB'), (43, '2 KB'), (86, '5 KB')]
   last: [(87382, '5.0 MB'), (174763, '10.0 MB')]

== insertion time per key is not flat
   mean insert    284 ns, worst  8820050 ns at n=174763 (31040x)
```

Seventeen resizes for 200,000 insertions, at sizes that roughly double (86, then … 87,382, then 174,763 — about 2/3 of each capacity, which is CPython's growth threshold). And the worst single insertion took **8.82 ms** against a mean of 284 ns — **31,040×** the average, at exactly the resize point n = 174,763.

That is L06's story one level up: a list's worst append was 52.1 µs against a 0.080 µs average (650×); a dict's worst insertion is 8.82 ms against 0.284 µs (31,040×). Both are amortised O(1) and both have a real spike, and the dict's is 48× more extreme because it rehashes rather than copies — every key must be re-hashed and re-probed, not just memmoved.

This is also why "amortised" is a warning in real-time systems, exactly as GTG says in L10's chapter: the average is fine, the tail is not.

## Divergences and caveats

| The book | Here |
| --- | --- |
| Table 10.1 over 230,000 English words | 20,000 synthetic 8-letter words; the *shape* is reproduced, the counts are not comparable |
| Cyclic-shift hash recommended at shift 5 | Confirmed as one of the good shifts, but 4, 7 and 12 are equally good here and 8, 11, 13 are terrible |
| Chaining's buckets as `UnsortedTableMap`s | Plain Python lists, so the probe measures the scheme and not the nested class |
| Open addressing with linear probing | Quadratic probing and double hashing are described, not measured |
| Resizing threshold λ < 0.9 (chaining) | CPython's dict resizes at 2/3; the measured sequence is CPython's, not the book's |

## Limits of this lesson

- **No universal/MAD hashing** — that is L20's subject with TADM 6.3–6.5.
- **No deletion in the open-addressing table**, which needs tombstones; the probe's tables are insert-and-lookup only.
- **One synthetic vocabulary**; the 230,000-word experiment is cited, not repeated.
- **Probes are counted for `hash()` of `str` only**; integer keys hash to themselves and behave differently under compression.
- **The adversarial construction uses a subclass**, which is not available for built-in types; the real attack surface is the randomised string hash.

## Connections

- **L18** is the baseline these tables beat — 167 ns against 364,732 ns.
- **L20** replaces the fixed hash with a randomised family so the adversary cannot precompute collisions.
- **L21** adds ordering to hashing; Python's dict remembers insertion order via a separate array.
- **L06** is the amortised-resize story this lesson's 31,040× spike repeats.
- **L10** is the linked-list walk that an overflowing bucket degrades into.
- **L30** measures the same hash-table workload against trees under an adversarial key set.

## Questions this lesson should let you answer

1. What must a hash function do, and what makes one "good"?
2. Why does a sum of ordinals collapse on anagrams?
3. Why can a hash with 19,813 distinct values still use only 343 buckets?
4. Why must keys be immutable to be hashable?
5. Why does CPython randomise string hashes per process?
6. Why is `hash(-1)` equal to −2?
7. How do chaining and linear probing differ at λ = 0.99?
8. What is the worst case for both schemes, and how do you construct it?
9. Why is a dict's worst insertion 31,040× its average?
10. What does "amortised" hide, and who cares?

## Exercises

1. Hash 20,000 generated words with a sum of ordinals and count the buckets used.
2. Repeat with a polynomial hash and compare the worst bucket size.
3. Show that anagrams collide under the sum and not under the polynomial.
4. Sweep the cyclic-shift amount and find the bad ones.
5. Print `hash("key")` in two separate processes.
6. Implement chaining and linear probing and count probes at five load factors.
7. Construct 2,000 colliding keys and measure both schemes.
8. Show that open addressing needs tombstones to delete correctly.
9. Instrument a dict to find its resize points and the worst insertion time.
10. Compare the worst-case insert spike with L06's list append spike.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Hash tables are practical | TADM p. 93 | "Hash tables are a very practical way to maintain a dictionary." |
| Why they are fast | TADM p. 93 | "They exploit the fact that looking an item up in an array takes constant time once you have its index." |
| The goal of h | GTG p. 411 | "The goal of a hash function, h, is to map each key k to an integer in the range [0,N −1]" |
| What "good" means | GTG p. 411 | "We say that a hash function is "good" if it maps the keys in our map so as to sufficiently minimize collisions." |
| Hashability | GTG p. 415 | "only immutable data types are deemed hashable in Python" |
| Why immutability | GTG p. 415 | "This restriction is meant to ensure that a particular object's hash code remains constant during that object's lifespan." |
| Separate chaining | GTG p. 417 | "A simple and efficient way for dealing with collisions is to have each bucket A[ j] store its own secondary container" |
| Open addressing | TADM p. 94 | "Open addressing maintains the hash table as a simple array of elements (not buckets)." |
| Probing | TADM p. 94 | "On each insertion, we check to see whether the desired cell is empty; if so, we insert the item there." |
| Keep λ below 1 | GTG p. 420 | "it is important that the load factor, λ = n/N, be kept below 1" |
| Chaining tolerates 0.9 | GTG p. 420 | "Experiments and average-case analyses suggest that we should maintain λ < 0.9 for hash tables with separate chaining." |
| Clustering | GTG p. 420 | "as the load factor λ grows beyond 0.5 and starts approaching 1, clusters of entries in the bucket array start to grow as well" |

All twelve quotes are verified against the PDFs' own page labels by `python3 scripts/data/verify-lesson-citations.py --course level-05-data-structures`. The transcript is `docs/level-05-data-structures/probes/L19-hashing.py`.
