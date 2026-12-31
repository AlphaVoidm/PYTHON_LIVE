# Access frequencies: the workload decides between the representations

GTG's case study builds one ADT with two implementations that disagree about what to optimise, and the disagreement is the lesson. The ADT is a favourites list: "Keeping such access counts allows us to know which elements are among the most popular." (GTG p. 286) Two operations matter — `access(e)`, which bumps a count, and `top(k)`, which reports the leaders.

The first implementation keeps the list sorted by count, so the rank of an element *is* its popularity. The second throws the order away and uses recency instead: "each time we access an element we move it all the way to the front of the list" (GTG p. 289). The argument for the second is a claim about real workloads: "once an element is accessed it is more likely to be accessed again in the near future" — "Such scenarios are said to possess locality of reference." (GTG p. 289)

Both books' framing is that this is a bet about the access distribution, and a bet can be checked.

## The two implementations, on identical node hops

The probe implements both over the same hand-rolled doubly linked list from L11, with sentinels, and counts node hops so that the comparison is structural rather than a measurement of Python's interpreter loop.

```console
$ python3 docs/level-05-data-structures/probes/L12-favorites.py
== the workload decides, not the data structure
              workload           model        time         hops  hops/access
  zipf s=1.2, 500 keys   move-to-front     64.6 ms  1,204,511        60.2
  zipf s=1.2, 500 keys sorted by count     85.2 ms  1,682,134        84.1
     uniform, 500 keys   move-to-front    178.2 ms  4,969,804       248.5
     uniform, 500 keys sorted by count    417.8 ms  9,431,784       471.6
```

Two things in that table are worth more than the totals.

**The first is that the workload moves both columns.** Under a Zipf distribution over 500 keys — the shape of real popularity, where rank 1 is accessed far more than rank 100 — move-to-front needs **60.2** hops per access. Under a uniform distribution over the same 500 keys it needs **248.5**, almost exactly n/2. The structure did not change; the distribution did, and the cost quadrupled.

**The second is that move-to-front won both rows**, and that is not the result the chapter's framing predicts. GTG's argument for sorted order is that "if e is the kth most popular element in the favorites list, then accessing it takes O(k) time" (GTG p. 289) — so a sorted list should reach the popular elements in a few hops. It does, but its `access` also has to *re-place* the element after incrementing its count, and that is a second walk. The probe pays it honestly, and it costs about as much as the first: 84.1 hops against 60.2 under Zipf, 471.6 against 248.5 under uniform (two walks of n/2).

Move-to-front's move is two pointer writes, O(1), because L11's list knows each node's neighbours. That is the whole advantage, and it is structural: the sorted version must find the new position, and the move-to-front version already knows it.

## Locality is not the same as popularity

The distinction the chapter is careful about — and the probe makes visible — is that recency and frequency are different signals. With five hot keys accessed repeatedly:

```console
== locality: the same top five keys, repeatedly
     move-to-front:    7.28 ms,   59,649 hops,   3.0 per access
   sorted by count:   10.74 ms,  116,293 hops,   5.8 per access
```

**3.0 hops per access** for move-to-front, because whatever was just accessed is at the front and is likely to be next. A sorted list reaches the same elements in about 5.8 hops — twice as far, because being popular is not the same as being recent when only five keys exist.

## The price is paid in `top(k)`

The sorted representation's reward is not `access`; it is `top`. And GTG states the cost in a sentence that can be timed: "This implementation of method top takes O(kn) time." (GTG p. 290) — k scans over n entries, because the list no longer knows which element is largest.

```console
== top(10) on a 500-entry favourites list
   move-to-front  top(10):    269.8 us  (k scans of n entries)
   sorted by count top(10):      1.0 us  (one walk of k entries)
   ratio: 262x
```

**262×.** The two implementations are mirror images: one makes `access` cheap and `top` expensive, the other the reverse. Neither is wrong, and the choice depends on which operation the application calls — a browser history asks `access` on every navigation and `top` on a settings screen; a leaderboard asks `top` on every render.

## TADM's version of the same move

Skiena's Section 3.6 is a war story about triangle strips, but its reusable content is a table of priority-queue operations and one observation about how the *table* is a lie unless you are allowed to keep extra state:

> "The trick is using an extra variable to store a pointer/index to the minimum entry in each of these structures" (TADM p. 89)

With an extra variable, `find-minimum` becomes O(1) on an unsorted array, a sorted array and a balanced tree alike — while `insert` and `delete-minimum` still differ. That is the same manoeuvre as the favourites list: **the representation you choose determines which operation is a scan and which is a lookup**, and a cached pointer can convert one into the other at the cost of keeping it correct on every update.

The probe's sorted list is exactly this pattern: the ordering is the cached answer to `top`, and every `access` pays to maintain it. Move-to-front refuses to maintain it and pays at `top` instead.

## The version you would actually write

```console
== the version you would actually write
   move-to-front list:   46.42 ms
   dict + nlargest:       1.337 ms  (35x faster)
   dict version top ten: [(0, 4761), (1, 2124), (2, 1306), (3, 938), (4, 682)]
```

A dictionary of counts plus `heapq.nlargest` is **35× faster** than the move-to-front list and produces the identical top ten. This is not an argument against the chapter — the chapter is teaching the trade-off, and the dictionary is the trade-off resolved by a data structure that arrives in L21 with an O(1) `access` *and* cheap `top`.

The honest reading: the linked-list implementations of this ADT are the pedagogical version; the dict version is what production code does; and the reason the dict version works is exactly the reason the chapter's two versions differ — it chooses a representation whose cheap operation is the one the workload calls.

## Closing the unit: the array-versus-link ledger

GTG closes the chapter with the decision this unit has been assembling:

> "There is not a one-size-fits-all solution, as each offers distinct advantages and disadvantages." (GTG p. 292)

and the two advantages it names are precisely the two the probes measured:

> "Arrays provide O(1)-time access to an element based on an integer index." (GTG p. 292)

> "Operations with equivalent asymptotic bounds typically run a constant factor more efficiently with an array-based structure versus a linked structure." (GTG p. 292)

| Operation | Array (measured) | Linked (measured) | Winner |
| --- | --- | --- | --- |
| Index read | 27 ns (L10) | 0.83 ms to the middle at n=100k (L10) | array, 30,542× |
| Insert at front | 3,264–12,782 ns, growing (L10) | 180–218 ns, flat (L10) | linked, 59× |
| Scan / sum | 4.43 ms per 1M (L10) | 50.03 ms per 1M (L10) | array, 11.3× |
| Delete from tail | O(1) `pop()` (L07: 63.2 ns) | 366× slower than doubly linked at n=16k (L11) | array, by default |
| Delete a held node | not expressible | O(1) pointer writes (L11) | linked |
| Memory | 39.9 B per int (L10) | 79.9–87.9 B per node (L10–L11) | array, 2× |

The table is the unit's answer: the array wins every operation that is expressed as a position in a contiguous range, the linked list wins every operation expressed as "this element, wherever it is", and the memory column goes to the array in both books' framing *and* in measurement.

## Divergences and caveats

| The book | Here |
| --- | --- |
| Sorted favourites list claimed to reach popular elements in O(k) | True of the search, but the re-placement scan is not counted there; measured as 84.1 hops against 60.2 |
| Move-to-front's `top` as O(kn) | Reproduced and timed: 262× behind the sorted version at n=500, k=10 |
| GTG's `top` copies then scans k times | Implemented as written, including the copying, so the ratio is fair |
| TADM 3.6's war story is about meshes | Only its find-minimum table is used here; the mesh material is L27's subject |
| Dict-and-heap as the practical answer | Measured at 35× and recorded as outside the chapter's intended comparison |

## Limits of this lesson

- **One workload family.** Zipf s=1.2 and uniform are two points, not a sweep; the crossover between the representations is inferred, not located.
- **No adaptive heuristic** beyond move-to-front: transpose, frequency-scaled ordering and count-based reordering are described in the exercises but not measured.
- **Hop counts include the sentinel walk** consistently for both, so the comparison is fair; the absolute numbers are implementation-specific.
- **`top(k)` is measured at k=10, n=500** only; the O(kn) claim is checked at one point.
- **No concurrency**, so cache-line contention and lock-free favourites lists are out of scope.

## Connections

- **L10–L11** supply the nodes, sentinels and O(1) unlink this lesson spends; the *ledger* above is their summary.
- **L09** introduced the ADT-versus-representation distinction this case study applies.
- **L13** moves from linear to hierarchical order, where search stops being a walk.
- **L21** provides the dictionary with O(1) access that makes this whole trade-off vanish.
- **L30** revisits the sorted-versus-heuristic question with a proper adversarial analysis.

## Questions this lesson should let you answer

1. What two operations does the favourites ADT expose, and which implementation favours which?
2. Why does the sorted list's `access` pay two walks?
3. Why is move-to-front's move O(1) on a doubly linked list?
4. What does "locality of reference" mean, and why is it not the same as popularity?
5. Why did move-to-front win both the Zipf and the uniform rows?
6. How much does `top(10)` cost on each representation, and why?
7. What does TADM's extra-variable trick have in common with the sorted list?
8. Why is a dict-plus-heap 35× faster, and what does it give up?
9. According to GTG, what are the two advantages of arrays, and which measurements confirm them?
10. Which single row of the ledger decides an implementation for you?

## Exercises

1. Implement both favourites lists over L11's doubly linked nodes and count hops.
2. Run both on a Zipf workload and on a uniform workload and compare hops per access.
3. Explain why the sorted version pays two walks and move-to-front pays one.
4. Time `top(10)` on both and reproduce the 262× gap.
5. Implement `top(k)` with `heapq.nlargest` over a dict of counts and compare.
6. Add the transpose heuristic (swap with predecessor) and measure it.
7. Sweep Zipf's s from 0.8 to 1.6 and find where move-to-front stops winning.
8. Implement find-minimum with TADM's extra variable and confirm the O(1) claim.
9. Measure memory per entry for both representations.
10. Argue from the ledger which structure a browser history should use, and why.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| What access counts buy | GTG p. 286 | "Keeping such access counts allows us to know which elements are among the most popular." |
| Sorted access is O(rank) | GTG p. 289 | "if e is the kth most popular element in the favorites list, then accessing it takes O(k) time" |
| Locality premise | GTG p. 289 | "once an element is accessed it is more likely to be accessed again in the near future" |
| The name for it | GTG p. 289 | "Such scenarios are said to possess locality of reference." |
| The heuristic | GTG p. 289 | "each time we access an element we move it all the way to the front of the list" |
| `top` on move-to-front | GTG p. 290 | "This implementation of method top takes O(kn) time." |
| Arrays index in O(1) | GTG p. 292 | "Arrays provide O(1)-time access to an element based on an integer index." |
| Constant factors favour arrays | GTG p. 292 | "Operations with equivalent asymptotic bounds typically run a constant factor more efficiently with an array-based structure versus a linked structure." |
| No universal winner | GTG p. 292 | "There is not a one-size-fits-all solution, as each offers distinct advantages and disadvantages." |
| The extra-variable trick | TADM p. 89 | "The trick is using an extra variable to store a pointer/index to the minimum entry in each of these structures" |

All ten quotes are verified against the PDFs' own page labels by `python3 scripts/data/verify-lesson-citations.py --course level-05-data-structures`. The transcript is `docs/level-05-data-structures/probes/L12-favorites.py`.
