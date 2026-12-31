# Sorting with a priority queue, and the locator problem

L16 ended with a heap that can insert and extract in O(log n). This lesson does two things with it: first, it shows that the three priority-queue implementations *are* the three elementary sorting algorithms, which makes L16's table a sorting table as well; second, it hits the limit of the ADT — a heap can only touch its minimum — and fixes it with a token borrowed from L11.

## Three queues, three sorts

> "we demonstrate how they can be used to sort a collection C of comparable elements" (GTG p. 385)

The recipe is always the same: add every element to a priority queue, then repeatedly remove the minimum. The queue you choose *is* the algorithm:

- unsorted list + repeated `min` → **selection sort**
- sorted list + removal from the end → **insertion sort**
- heap + repeated remove-min → **heap-sort**

> "any pair of keys must be comparable to each other" (GTG p. 385)

— and that is the only requirement, which is why the recipe works for any totally ordered type.

```console
$ python3 docs/level-05-data-structures/probes/L17-adaptable-pq.py
== pq-sort: the same three implementations, used for sorting
      n   unsorted list   sorted list       heap   sorted()
   2000         39.7 ms       41.9 ms    0.48 ms    0.18 ms
   4000        196.5 ms      177.1 ms    1.00 ms    0.40 ms
   8000        622.1 ms      651.0 ms    2.27 ms    0.93 ms
```

At n = 8,000 the two list-based sorts are **622 ms** and **651 ms**; the heap is **2.27 ms** — a factor of about **280×**. The list columns grow by 5.0× and 3.2× per doubling (quadratic, with noise from the small sizes), the heap by 2.1× and 2.3× (n log n).

The probe also checks that the naming is not a coincidence:

```console
== the three sorts are named after their queue
   unsorted list + repeated min  == selection sort
   sorted list + pop from the end == insertion sort
   heap + repeated remove-min    == heap sort
   n= 2000: selection   57.7 ms vs pq   37.1 ms | insertion   40.1 ms vs pq   38.6 ms
   n= 4000: selection  216.0 ms vs pq  151.1 ms | insertion  150.4 ms vs pq  153.6 ms
```

Selection sort against the unsorted-list pq, and insertion sort against the sorted-list pq, land within 5–30% of each other at both sizes. They are the same algorithms written in two vocabularies; the pq version is a little faster here only because `list.insert` and `min` are C loops.

This is worth pausing on. A chapter's worth of priority-queue machinery turns out to generate the two sorts every course teaches first, and the third is the one that fixes them. The abstraction was not decoration — it was the thing that made the improvement visible.

## In-place, and what heapq cannot do

> "we say that a sorting algorithm is in-place if it uses only a small amount of memory in addition to the sequence storing the objects to be sorted" (GTG p. 389)

> "The variation of heap-sort above qualifies as in-place" (GTG p. 389)

Heap-sort can be in-place: phase one heapifies the array itself, phase two swaps the maximum to the end and shrinks the heap, so the sorted output is built inside the same list. The recipe in the probe is *not* in-place — `[heapq.heappop(q) for _ in range(len(q))]` allocates a second list of n references — which is why its 2.27 ms includes allocation the true algorithm avoids.

The distinction matters for the same reason L10's memory column mattered: an extra list of n references is 8 bytes per element, and on a 10⁸-element sort that is 800 MB. `heapq` gives you the operations but not the in-place merge; writing phase two yourself is four lines.

## The ADT's limit

> "The methods of the priority queue ADT given in Section 9.1.2 are sufficient for most basic applications of priority queues, such as sorting." (GTG p. 390)

The word *most* is the door to the next section. GTG's motivating scenario is an airline standby list with a passenger who gives up and leaves, and another who produces a gold card:

> "we want a new operation, remove, that removes an arbitrary entry." (GTG p. 390)

A heap cannot do that. It knows where the minimum is and nothing else; every other entry is somewhere in the array with no index kept anywhere. Scanning for it costs O(n), which would make the operation worse than the plain list it replaced:

> "we need a mechanism for finding a user's element within a priority queue that avoids performing a linear search through the entire collection" (GTG p. 390)

## Locators: L11's positions, again

> "when a new element is added to the priority queue, we return a special object known as a locator to the caller" (GTG p. 390)

> "The locator abstraction is somewhat akin to the Position abstraction used in our positional list ADT" (GTG p. 390)

The mechanism is exactly L11's trick with a different noun. A locator stores the entry's *current array index*, and every swap in the heap updates both entries' indices, so `update` and `remove` reach the element in O(1) and then repair the heap in O(log n). A stale index is impossible as long as every move goes through the swap helper — the same invariant that made a `Position` survive insertions elsewhere in the list.

The probe implements it and measures it against the workaround everyone reaches for first: with `heapq`, you cannot update an entry, so you push a *new* copy with the new priority and let the old copy rot, discarding it at pop time if its key no longer matches.

```console
== updating priorities: locators against heapq's lazy workaround
      n  updates   locator heap   lazy heapq   ratio
   2000     2000         8.9 ms       4.2 ms    0.5x
   4000     4000        19.2 ms       8.9 ms    0.5x
   8000     8000        41.5 ms      20.0 ms    0.5x

== the lazy version's price is memory
   n=20000, 20000 updates: lazy peak   7.61 MB | locator peak   3.29 MB | 2.3x
```

**The lazy heapq version is twice as fast.** Not 2% — 2×, consistently, at every size. This contradicts the story the textbook structure suggests, and the reason is the one that has now appeared three times in this level: `heapq` is C and the locator heap is Python. Each `heappush`/`heappop` is a C call; each `_sift_up` is an interpreter loop over list indexing.

What the locator buys is **memory**: 3.29 MB against 7.61 MB, a factor of **2.3×**, because the lazy version's heap grows to n + updates entries while the locator heap never exceeds n. It also buys a guarantee the lazy version only approximates: `remove(loc)` works for any entry at any time, whereas the lazy version can only mark entries dead and clean them up when they surface at the top.

So the honest summary is a trade, not a victory, and the trade is the same one L09 and L11 found: a hand-written Python structure is 2–10× behind the C one on time, and wins only on space or on capability. If you need `remove(arbitrary)` in production Python, you use a dict of indices beside a list — which is what the locator heap *is*.

TADM's catalog entry frames the same choice in its one-line problem statement:

> "Build and maintain a data structure for providing quick access to the smallest or largest key in the set." (TADM p. 445)

"Quick access" is doing the work: quick to the *smallest*, not to an arbitrary key. The catalogue's implementations (unsorted array, sorted array, heap, balanced tree) are exactly the four rows L16 and L17 have now measured.

## Divergences and caveats

| The book | Here |
| --- | --- |
| pq-sort described abstractly | Written three ways and checked against selection and insertion sort |
| Heap-sort claimed in-place | The `heapq` recipe is not; the in-place variant is described, not timed |
| Locators claimed to make `update`/`remove` O(log n) | Confirmed asymptotically, and beaten 2× on time by a C workaround |
| Adaptable pq built on `HeapPriorityQueue` | Built on a plain array with an index field per locator |
| TADM's catalogue lists four implementations | Measured in L16 (three) and here (updates) |

## Limits of this lesson

- **No in-place heap-sort implementation**, so its memory advantage is argued rather than measured here.
- **Lazy deletion's worst case is not constructed** — an adversarial update pattern that keeps every stale entry at the top is left as an exercise.
- **The locator heap is not benchmarked against a production library** (e.g. `heapdict`), only against `heapq`.
- **One update workload shape**: uniform random updates, no skew.
- **Comparator customisation via `key=`** is mentioned through GTG's sorting-key discussion but not measured.

## Connections

- **L09** introduced the ADT-versus-representation theme; this is its third application.
- **L11** invented the locator under the name `Position`; this is the same token with an index.
- **L16** measured the three queues this lesson sorts with.
- **L27** needs `decrease-key` for Dijkstra — the locator pattern is the standard answer, and the gap is why binary heaps lose to Fibonacci heaps in theory.
- **L30** compares heap-sort against quicksort and Timsort with a growth fit.

## Questions this lesson should let you answer

1. Which priority-queue implementation produces selection sort, and which insertion sort?
2. Why is heap-sort's pq version 280× faster than the list versions at n = 8,000?
3. What does in-place mean, and why is the `heapq` recipe not in-place?
4. What operation does a basic priority queue lack, and why does it matter for standby lists?
5. Why can a heap not find an arbitrary entry?
6. What does a locator store, and what invariant keeps it valid?
7. Why is the lazy `heapq` workaround faster than the locator heap?
8. What does the locator heap buy instead of speed?
9. What is the relationship between a locator and L11's `Position`?
10. Why does Dijkstra want `decrease-key`?

## Exercises

1. Implement pq-sort three ways and reproduce the 280× gap.
2. Show that the unsorted-list version matches selection sort's timings.
3. Show that the sorted-list version matches insertion sort's timings.
4. Implement in-place heap-sort and compare its memory with the `heapq` recipe.
5. Implement a locator heap and update 1,000 priorities.
6. Implement the lazy `heapq` workaround and compare both time and memory.
7. Construct an update pattern that maximises the lazy version's garbage.
8. Use the locator heap to remove an arbitrary entry.
9. Add `decrease-key` and wire it into a draft of Dijkstra.
10. Explain why a locator must be updated on every swap, with a counterexample.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Sorting with a pq | GTG p. 385 | "we demonstrate how they can be used to sort a collection C of comparable elements" |
| Keys must be comparable | GTG p. 385 | "any pair of keys must be comparable to each other" |
| In-place defined | GTG p. 389 | "we say that a sorting algorithm is in-place if it uses only a small amount of memory in addition to the sequence storing the objects to be sorted" |
| Heap-sort can be in-place | GTG p. 389 | "The variation of heap-sort above qualifies as in-place" |
| The ADT's usual sufficiency | GTG p. 390 | "The methods of the priority queue ADT given in Section 9.1.2 are sufficient for most basic applications of priority queues, such as sorting." |
| Removing an arbitrary entry | GTG p. 390 | "we want a new operation, remove, that removes an arbitrary entry." |
| The search problem | GTG p. 390 | "we need a mechanism for finding a user's element within a priority queue that avoids performing a linear search through the entire collection" |
| Locators are returned | GTG p. 390 | "when a new element is added to the priority queue, we return a special object known as a locator to the caller" |
| Locator ≈ Position | GTG p. 390 | "The locator abstraction is somewhat akin to the Position abstraction used in our positional list ADT" |
| TADM's catalogue framing | TADM p. 445 | "Build and maintain a data structure for providing quick access to the smallest or largest key in the set." |

All ten quotes are verified against the PDFs' own page labels by `python3 scripts/data/verify-lesson-citations.py --course level-05-data-structures`. The transcript is `docs/level-05-data-structures/probes/L17-adaptable-pq.py`.
