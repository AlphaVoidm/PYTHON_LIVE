# Maps: the ADT, and the two list implementations it has to beat

GTG opens its map chapter with a claim about the language rather than the structure:

> "Python's dict class is arguably the most significant data structure in the language." (GTG p. 402)

and the vocabulary distinction the rest of the level depends on: "we use the term dictionary when specifically discussing Python's dict class, and the term map when discussing the more general notion of the abstract data type." (GTG p. 402)

Skiena says the same thing from the other side, in the sentence that defines the ADT by its use: "You stick an item into a dictionary so you can find it when you need it." (TADM p. 76) followed by the technical form, "The dictionary data type permits access to data items by content." (TADM p. 76) — access *by content*, not by position. That is the break from every structure in L05–L17: a list is addressed by index, a tree by shape, and a dictionary by key.

## The two implementation families

GTG gives two list-based maps before it introduces hashing, and they are the two obvious extremes.

**Unsorted table map** — "Map implementation using an unordered list" (GTG p. 409): insertion appends, so it is O(1); every lookup scans, so it is O(n).

**Sorted table map** — keys kept in order, lookups by binary search: O(log n) search, but insertion has to keep the order, which costs O(n) because of the shift (L07's row again).

Python's `dict` is the third thing, and the rest of this unit is about how it gets O(1). But this lesson is about what the two list versions cost when you actually use them, because that is the baseline any hash table has to beat.

## The word-frequency job

The book's case study is counting words, and it is the perfect map workload because it touches every key many times:

> "A map is an ideal data structure to use here, for we can use words as keys and word counts as values." (GTG p. 405)

```console
$ python3 docs/level-05-data-structures/probes/L18-maps.py
== the word-frequency job, three ways
   200,000 tokens drawn from a 5,000-word vocabulary (zipf s=1.1)
    implementation        time  distinct
     unsorted list   5507.2 ms     4,944
       sorted list    142.3 ms     4,944
              dict     11.9 ms     4,944
```

Two hundred thousand tokens, 4,944 distinct words, identical results from all three implementations — and **5,507 ms**, **142.3 ms**, **11.9 ms**. The unsorted map is **463×** slower than `dict`; the sorted map is 12× slower than `dict` but 39× faster than the unsorted one.

The sorted version's advantage here is not its O(log n) search — it is that a failing lookup in the unsorted map always scans the entire table, and in a Zipf corpus most tokens are *repeats*, so most lookups succeed early. Even so, the average scan is thousands of entries. The dict does it in one hash probe.

Note also that the sorted map's 142 ms is not free: the probe pays `bisect.insort` on every *new* key, and there are 4,944 of them in 200,000 tokens. Fewer distinct keys would make the sorted map look better, and a larger vocabulary would make it look worse. This is the L12 lesson again — the ratio depends on the access distribution, and running one corpus is not the same as knowing the answer.

## The seven operations, measured

TADM's Section 3.3 poses exactly the right question in its "Stop and Think" box: what are the costs of all seven fundamental dictionary operations — search, insert, delete, successor, predecessor, minimum, maximum — for an unsorted array and a sorted array? The probe answers with timings at n = 20,000:

```console
== the seven dictionary operations (TADM p. 76 asks for this table)
             operation    unsorted list    sorted list      dict
       search (by key)       364732 ns        472 ns    167 ns
                insert           73 ns       3639 ns    513 ns

== the operations a hash table cannot do at all
             operation    sorted list                   dict
                   min         175 ns            not defined
                   max         150 ns            not defined
    successor (bisect)         474 ns        no order to use
    predecessor (bisect)         470 ns        no order to use
```

Read the search row: the unsorted scan averages **364,732 ns** — 0.36 ms for *one* lookup — because the probe searches keys that are mostly absent, so every scan runs the full list. Binary search takes **472 ns**, a factor of **773×**. `dict` takes **167 ns**, another 2.8×.

Read the insert row for the reversal: unsorted insert is **73 ns** (append), sorted insert is **3,639 ns** (50× worse) because the shift dominates once n is large, and `dict` is 513 ns — slower than the unsorted append, because a hash table pays for hashing and probing on every entry, not just the ones that collide.

That is the entire trade in two rows. The unsorted map is a great *log* and a terrible *lookup*; the sorted map is a great *lookup* and a terrible *log*; the hash table is good at both and cannot do the rest.

## The four operations a hash table cannot do

The second table is the one usually left out. Minimum, maximum, successor and predecessor are all cheap on a sorted array — **175 ns**, **150 ns**, **474 ns**, **470 ns** — and all four are *undefined* on a `dict`, because a hash function destroys order by design. There is no "next key after k" in a structure that maps k to a random-looking index.

TADM's catalogue makes the same point structurally, ranking dictionaries as "one of the most important structures in computer science" (TADM p. 440) and then warning that "in practice, it is more important to avoid using a bad data structure than to identify the single best option available" (TADM p. 440). The warning cuts both ways here: choosing `dict` for a range query is using a bad data structure, and choosing a sorted list for 200,000 lookups is too.

## Why binary search is the right O(log n)

The comparison counts are worth seeing once because they are so much better than they look:

```console
== binary search counts comparisons, linear search counts n/2
   n=   1,000: worst binary search 10 comparisons, floor(log2 n)+1 = 10, linear average ~500
   n=1,000,000: worst binary search 20 comparisons, floor(log2 n)+1 = 20, linear average ~500,000
```

Doubling the data adds *one* comparison. A million entries take 20 comparisons where a linear scan takes 500,000 — a factor of 25,000 at that size, which is why the sorted map's 472 ns search stays flat while the unsorted map's 364,732 ns would double with the data.

This is the one place in the level where log n behaves almost like a constant, and it is the reason the sorted-array map remains useful in practice despite its O(n) updates: for read-mostly data, 20 comparisons is close enough to free.

## Python's own hierarchy

> "The Mapping class includes all nonmutating methods supported by Python's dict class, while the MutableMapping class extends that to include the mutating methods." (GTG p. 406)

GTG builds its maps on `MutableMapping` so that the concrete `get`, `pop`, `setdefault`, `update`, `keys` and `__eq__` come for free once `__getitem__`, `__setitem__`, `__delitem__`, `__iter__` and `__len__` exist. That is the template-method pattern from L01–L02 applied to the container ADTs, and it is why the book's `MapBase` is only 20 lines.

## Memory: the surprise goes the other way

```console
== memory: the same 100,000 items
   dict:   5.77 MB (57.7 B per item)
   list of pairs:   8.00 MB (80.0 B per item)
```

A `dict` holding 100,000 string→int items uses **5.77 MB**; a list of two-element lists holding the same items uses **8.00 MB**. After five lessons of "the array is smaller", the hash table wins — because a dict stores keys and values in a compact table of indices plus one entry array, with no per-item list object (L10 measured a list object at 56 bytes before its contents).

The caveat matters: this comparison is against a *list of lists*, which is the worst plausible representation. Against a list of tuples, or against two parallel arrays (one of keys, one of values), the numbers would be closer. The honest claim is not "dicts are compact" but "dicts are compact relative to a list of one Python object per item".

## Divergences and caveats

| The book | Here |
| --- | --- |
| `UnsortedTableMap` and `SortedTableMap` as classes | Implemented minimally (set/get/len) so the measurement is not about API completeness |
| `SortedTableMap` uses binary search for all positional lookups | Only key search is measured; range queries are described |
| Word frequency over a real document | A seeded Zipf corpus is used so the numbers are reproducible |
| TADM's table gives complexities | Given here as timings plus a comparison count, at n = 20,000 |
| dict as "the most significant data structure" | Measured: 463× the unsorted map, 12× the sorted one, on this workload |

## Limits of this lesson

- **No hashing yet.** This is the baseline; L19 implements the hash table and explains the numbers above.
- **No delete measurement**, though the seven-operation table calls for it; the two implementations delete by the same scan-or-shift argument as search and insert.
- **One vocabulary size and one token count** for the word-frequency job; the ratio depends on both.
- **The memory comparison is against a list of lists**, the least favourable list representation.
- **No `dict` internals** — no probe sequence, load factor or resize behaviour until L19.

## Connections

- **L07** is why the sorted map's insert is expensive: the shift.
- **L09** introduced the ADT/representation split; this is its map-shaped instance.
- **L19** implements the hash table and explains the 167 ns search.
- **L21** adds ordering back to hashing — the structure that does both, and the reason Python 3.7 dicts remember insertion order.
- **L22** gives the tree-based map with O(log n) in *all* the ordered operations.
- **L30** uses a map for the benchmark harness's memoisation.

## Questions this lesson should let you answer

1. What distinguishes a map from a list and from a tree?
2. Why is the unsorted map's insert O(1) and its search O(n)?
3. Why is the sorted map's search O(log n) and its insert O(n)?
4. Which four operations does a hash table lose, and why?
5. How many comparisons does binary search need at n = 1,000,000?
6. Why did the unsorted map take 5.5 seconds on 200,000 tokens?
7. Why is `dict` insertion slower than appending to a list?
8. What does `MutableMapping` give an implementor for free?
9. When is a sorted list a better map than a dict?
10. Which representation did the memory measurement favour, and why is that comparison unfair?

## Exercises

1. Count word frequencies three ways on a seeded corpus and compare times.
2. Vary the vocabulary size and show how the sorted map's advantage changes.
3. Time all seven dictionary operations on both list implementations.
4. Show that `dict` has no successor function by trying to find one.
5. Count binary-search comparisons at three sizes.
6. Measure dict memory against a list of tuples and against parallel arrays.
7. Implement `SortedTableMap.delete` and measure its cost.
8. Implement `find_min`/`find_max` on the sorted map in O(1).
9. Use `MutableMapping` to get `get`, `pop` and `update` for free.
10. Argue from the two tables which map a read-mostly cache should use.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| dict's significance | GTG p. 402 | "Python's dict class is arguably the most significant data structure in the language." |
| dictionary vs map | GTG p. 402 | "we use the term dictionary when specifically discussing Python's dict class, and the term map when discussing the more general notion of the abstract data type" |
| The case study | GTG p. 405 | "A map is an ideal data structure to use here, for we can use words as keys and word counts as values." |
| Mapping ABCs | GTG p. 406 | "The Mapping class includes all nonmutating methods supported by Python's dict class, while the MutableMapping class extends that to include the mutating methods." |
| The unsorted map | GTG p. 409 | "Map implementation using an unordered list" |
| Access by content | TADM p. 76 | "The dictionary data type permits access to data items by content." |
| Why you use one | TADM p. 76 | "You stick an item into a dictionary so you can find it when you need it." |
| The catalogue's judgement | TADM p. 440 | "The abstract data type "dictionary" is one of the most important structures in computer science." |
| Avoiding bad choices | TADM p. 440 | "in practice, it is more important to avoid using a bad data structure than to identify the single best option available" |

All nine quotes are verified against the PDFs' own page labels by `python3 scripts/data/verify-lesson-citations.py --course level-05-data-structures`. The transcript is `docs/level-05-data-structures/probes/L18-maps.py`.
