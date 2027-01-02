# The benchmark project: the book's projects, executed

The last lesson of the level takes GTG's chapter-15 projects — which ask the reader to *determine experimentally* what the text argues in prose — and runs them. It is a fitting close because it produced two results that contradict the book, and one that contradicts the intuition the whole level has been building.

## Project 1: the page-miss exercises, done by hand and by machine

GTG's reinforcement exercises specify an exact cache, an exact sequence and an exact answer:

> "Consider an initially empty memory cache consisting of four pages. How many page misses does the LRU algorithm incur on the following page request sequence: (2,3,4,1,2,5,1,3,5,4,1,2,3)?" (GTG p. 717)
> "How many page misses does the FIFO algorithm incur on the following page request sequence" (GTG p. 717)
> "What is the maximum number of page misses that the random algorithm incurs on the following page request sequence" (GTG p. 717)

```console
   sequence [2, 3, 4, 1, 2, 5, 1, 3, 5, 4, 1, 2, 3]
        lru: 9 misses
       fifo: 7 misses
    optimal: 6 misses
     random: 6 to 11 misses over 2,000 seeds, median 7, most often 7
```

**LRU 9, FIFO 7, optimal 6.** Streaming through four pages, LRU does *worse* than FIFO on this sequence — the classic LRU pathology on a cyclic scan, where the least-recently-used page is exactly the one about to be needed. Random spans 6 to 11 depending on the coin flips, with 7 the modal answer, so the exercise's "maximum" is 11 and its expected answer 7.

## Project 2: the same policies on a workload too big to check by hand

```console
   200,000 requests over 5,000 pages, cache 200 pages (4.0% of the space)
       fifo:  80,806 misses ( 40.4%),  192.5 ms
        lru:  70,733 misses ( 35.4%),  325.7 ms
     random:  80,857 misses ( 40.4%),  229.6 ms
    optimal:  43,126 misses ( 21.6%), 2184.3 ms
```

LRU beats FIFO by 12% here, and both are far from optimal: **LRU misses 1.64× as often as Belady's algorithm, FIFO and random 1.87×**. Optimal replacement costs 10× the CPU of FIFO because it scans the cache for the page needed furthest in the future — and it cannot be implemented at all online. It is a yardstick, not a candidate.

The two projects together say something the small exercise alone cannot: LRU's loss to FIFO on 13 requests reverses on 200,000, so the exercise teaches the *mechanism* and the simulation teaches the *expectation*.

## Project 3: four allocation strategies on one request stream

> "Write a Python class that simulates the best-fit, worst-fit, first-fit, and next-fit algorithms for memory management." (GTG p. 719)
> "Determine experimentally which method is the best under various sequences of memory requests." (GTG p. 719)

5,000 requests against a 1,024-block heap, 45% of them deallocations, holes coalesced on every free:

```console
      policy  failed allocs  blocks in use  free holes  largest hole
       first            286            819          35            38
        best            281            869          24            35
       worst            340            756          40            13
        next            297            805          36            17
```

This **contradicts the text twice**. GTG says:

> "the best-fit algorithm tends to produce the worst external fragmentation, since the leftover parts of the chosen holes tend to be small." (GTG p. 700)

but best-fit produced the **fewest failed allocations (281), the most blocks in use (869) and the fewest holes (24)** — the best result of the four. And:

> "The worst-fit algorithm attempts to avoid this problem by keeping contiguous sections of free memory as large as possible." (GTG p. 700)

but worst-fit left the **smallest** largest hole (13 against first-fit's 38), because it always consumes the biggest hole and leaves a small remnant. On this workload worst-fit was the worst policy, exactly as its own designer's intuition would not predict.

The caveat belongs with the claim: my metric is *failed allocations* on one synthetic request stream, and GTG's claim is about fragmentation in general. A different stream — one with larger requests arriving later — could restore the textbook ordering. What the measurement establishes is narrower and still useful: **the claim is not a law, and the exercise it asks for is the only way to know.**

## Project 4: block size, transfers and the point of diminishing returns

> "Implement the B-tree data structure, assuming a block size of 1024 and integer keys." (GTG p. 719)
> "Test the number of "disk transfers" needed to process a sequence of map operations." (GTG p. 719)

and the parametric version, which is the same tree with b passed in:

> "Write a Python class that implements all the methods of the ordered map ADT by means of an (a,b) tree, where a and b are integer constants passed as parameters to a constructor." (GTG p. 719)

100,000 keys, 20,000 lookups:

```console
    order b  keys/block  height  transfers  build ms  search us
         16          15       5       4.99       143      1.584
         64          63       3       3.00       111      1.014
        256         255       3       3.00        96      0.960
      1,024       1,023       2       2.00       101      1.006
      4,096       4,095       2       2.00       169      0.943
```

Transfers fall 5 → 3 → 2 as b grows and then **stop falling**: 1,024 keys per node and 4,096 keys per node are both two transfers, because the second level was already gone. Wall-clock search time tracks the transfers only loosely (1.584 → 0.943 µs) — past 1,024 keys per node, the extra in-node comparisons cost as much as the level they saved. This is L29's trade in its final form: **b is chosen where the transfer cost stops dominating, which is where a node stops fitting a block.**

## The five containers, one workload

n = 30,000 keys, 50,000 lookups, a range window holding 47 keys, 20,000 `min` calls:

```console
        container  build ms  lookup ns    min ns  range us                      notes
     sorted array       4.4        401        22      3.62 O(n) insert, terrible updates
             dict       2.4         64       n/a    936.93      no order: min is O(n)
              avl     258.4        798       241       n/a ordered, O(log n) everything
              heap       1.0        n/a        23       n/a    min only; no key lookup
```

Read it as a scoreboard with no overall winner:

- **Build:** heap 1.0 ms < dict 2.4 < sorted 4.4 < AVL 258.4 — the balanced tree costs **250×** the heap to build, and that is the price of maintaining order.
- **Lookup:** dict **64 ns** < sorted 401 < AVL 798. The hash table wins by 12× over the tree, exactly as L18/L23 measured.
- **Min:** sorted array 22 ns ≈ heap 23 ns, both O(1) by construction; AVL 241 ns because it walks to the leftmost node — the trees' ordered maintenance does not make the extreme cheap.
- **Range of 47 keys:** sorted array **3.62 µs** against the dict's 937 µs scan — **259×**, the same lesson as L21, L22 and L26.
- **Coverage:** the dict cannot do `min` or range; the heap cannot do lookup; the sorted array cannot insert without O(n) shifts; only the AVL tree does all four.

That is the level in one table. Every container is the best in one column and disqualified in another, which is why the answer to "which data structure?" is always a workload, never a container.

## What thirty-one lessons measured

The level's arc, in its own numbers:

| claim | measured | lesson |
| --- | --- | --- |
| Doubling makes append amortised O(1) | 86 resizes per 1,000,000 appends | L02 |
| `pop(0)` is the queue mistake | 59× behind `deque`; 1,393 ms vs 23.8 ms | L09, L14 |
| Hashing beats ordered search on lookup | 463× over a sorted list; dict 167 ns vs list 364,732 ns | L18 |
| Balanced trees give the log bound | 16.8 comparisons against log₂(10⁵) = 16.6 | L23 |
| A skip list trades shape for update | 228× over a dict scan for range queries | L21 |
| Amortised ≠ per-operation | splay: 5.4 visits per access on a scan, 2,000 on the first | L24 |
| The constant factor is often the story | 147.7× for the same best-fit packing algorithm | L30 |
| The book is not always right | best-fit claim not reproduced | L31 |

The through-line is not any single structure. It is that **every claim in this level was converted into a measurement, and the measurements repeatedly disagreed with the argument** — sometimes in the book's favour (the AVL bound is tight), sometimes not (best-fit, LFU's cost, the splay tree's wall clock).

## Divergences and caveats

| The book | Here |
| --- | --- |
| R-15.5–15.7 ask for hand-computed misses | Computed by program for LRU/FIFO/optimal and by 2,000 random seeds |
| P-15.22 asks for a simulation class | A simulator with coalescing, four policies, and a failure/utilisation/hole report |
| P-15.23 asks for an (a,b) tree with parameters | The same B-tree at five orders, with transfers and search time per order |
| P-15.24 assumes a 1,024-byte block | Transfers counted, not performed; block size stands in for keys per node |
| GTG's claims about best-fit and worst-fit | Measured, and contradicted on this workload |

## Limits of this lesson

- **One request stream** for the allocation comparison; the claim it contradicts may hold for other streams.
- **One workload** for the five-container table, at one size, with 47-key range queries.
- **No real disk** anywhere in the B-tree numbers (as in L29).
- **The benchmark is CPython-specific**; a C implementation would compress the container differences 5–10×.
- **The closing summary is a summary of this level**, not of data structures in general; graphs, string algorithms beyond prefixes, and concurrency are outside what it measured.

## Connections

- **L02** and **L09** are the array and deque decisions; **L18–L21** the hash and skip-list ones.
- **L22–L25** are the four ordered trees; **L26** the text structures; **L27–L29** graphs, memory and external memory.
- **L30** built the decision map that this lesson tests on one workload.
- **L28** explains why the memory column matters as much as the time column.

## Questions this lesson should let you answer

1. Why can LRU be worse than FIFO on a cyclic scan?
2. What is the optimal replacement policy, and why can it not be deployed?
3. Why does best-fit beat first-fit on some workloads and lose on others?
4. Why did worst-fit leave the smallest holes here?
5. Why do transfers stop falling as block size grows?
6. Which container builds fastest, and what does it give up?
7. Which container wins a 47-key range query, and by how much?
8. Why is only the balanced tree able to serve all four operations?
9. What did the level's measurements contradict the books on?
10. Which claim in this level would you most want to re-measure for your own workload?

## Exercises

1. Compute the LRU misses for the 13-request sequence by hand and CHECK against 9.
2. Do the same for FIFO (7) and optimal (6).
3. Run the random policy over 2,000 seeds and report the distribution.
4. Simulate first-fit, best-fit, worst-fit and next-fit on your own request stream.
5. Change the request size distribution and see whether the best-fit result reverses.
6. Build B-trees at five orders and count transfers per lookup.
7. Find the order at which transfers stop decreasing.
8. Run the five-container workload with twice as many range queries.
9. Add a trie to the table and report the prefix column.
10. Pick the container for a system you own, and justify it with a measurement rather than a name.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Best-fit fragments badly | GTG p. 700 | "the best-fit algorithm tends to produce the worst external fragmentation, since the leftover parts of the chosen holes tend to be small." |
| Worst-fit tries to keep holes large | GTG p. 700 | "The worst-fit algorithm attempts to avoid this problem by keeping contiguous sections of free memory as large as possible." |
| Exercise R-15.5 | GTG p. 717 | "Consider an initially empty memory cache consisting of four pages. How many page misses does the LRU algorithm incur on the following page request sequence: (2,3,4,1,2,5,1,3,5,4,1,2,3)?" |
| Exercise R-15.6 | GTG p. 717 | "How many page misses does the FIFO algorithm incur on the following page request sequence" |
| Exercise R-15.7 | GTG p. 717 | "What is the maximum number of page misses that the random algorithm incurs on the following page request sequence" |
| Project P-15.22 | GTG p. 719 | "Write a Python class that simulates the best-fit, worst-fit, first-fit, and next-fit algorithms for memory management." |
| The same project's instruction | GTG p. 719 | "Determine experimentally which method is the best under various sequences of memory requests." |
| Project P-15.23 | GTG p. 719 | "Write a Python class that implements all the methods of the ordered map ADT by means of an (a,b) tree, where a and b are integer constants passed as parameters to a constructor." |
| Project P-15.24 | GTG p. 719 | "Implement the B-tree data structure, assuming a block size of 1024 and integer keys." |
| The same project's measurement | GTG p. 719 | "Test the number of "disk transfers" needed to process a sequence of map operations." |

All ten quotes are verified against the PDFs' own page labels by `python3 scripts/data/verify-lesson-citations.py --course level-05-data-structures`. The transcript is `docs/level-05-data-structures/probes/L31-benchmark-project.py`.
