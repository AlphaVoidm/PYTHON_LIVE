# Doubly linked lists: paying one pointer for symmetry

The singly linked list from L10 had a lopsided cost profile, and GTG names the reason precisely:

> "there are limitations that stem from the asymmetry of a singly linked list." (GTG p. 270)

The consequence is operational, not aesthetic: "we cannot efficiently delete an arbitrary node from an interior position of the list if only given a reference to that node" (GTG p. 270). To unlink a node you must rewrite its predecessor's `next`, and from the node alone the predecessor is unreachable.

The fix costs exactly one pointer per node, and this lesson measures what that pointer buys and what it charges.

## What the second pointer costs

```console
$ python3 docs/level-05-data-structures/probes/L11-doubly-linked.py
== what the second pointer costs
   singly linked   100,000 nodes:   7.99 MB ( 79.9 B per node)
   doubly linked   100,000 nodes:   8.79 MB ( 87.9 B per node)
   SNode object 32 B, DNode object 40 B
```

**+8 bytes per node**, exactly as expected: 32 → 40 bytes for the object, 79.9 → 87.9 traced. Ten percent more memory for the entire structure, and the whole point of L10 — that a linked list already spends two to three times a list's memory on structure — gets slightly worse. If the doubly linked list is worth it, it has to buy something proportional.

## What it buys: deleting from the tail

```console
== deleting from the tail: the singly linked list has to walk
       n   singly: build + drain   doubly: build + drain   ratio  singly doubling
    4000               139.94 ms                  1.47 ms     95x              for 2x n
    8000               555.16 ms                  3.12 ms    178x         4.0x for 2x n
   16000              2307.21 ms                  6.31 ms    366x         4.2x for 2x n
```

Each row builds `n` nodes and then removes every one from the tail. The singly linked column multiplies by **4.0 and 4.2** when `n` doubles — quadratic, because every removal walks to the end. The doubly linked column multiplies by about **2.1** — linear, because `trailer.p` *is* the predecessor.

At n = 16,000 the ratio is **366×**, and it is still growing: the two columns are O(n²) and O(n). This is the measurement that justifies the extra pointer, and it is worth comparing with L09's queue: `pop(0)` on a list and `remove_last` on a singly linked list are the same defect — an O(n) operation hidden inside an interface that claims otherwise.

## Sentinels: the other thing the extra pointers pay for

> "we can treat all insertions in a unified manner, because a new node will always be placed between a pair of existing nodes." (GTG p. 271)

> "the slight extra space devoted to the sentinels greatly simplifies the logic of our operations." (GTG p. 271)

With a `header` and a `trailer` that point at each other in an empty list, there is no empty-list case at all: `insert_between(e, trailer.p, trailer)` is correct for the first element and for the millionth. L10's `LinkedQueue` had to branch — `if self._size == 0: self._head = newest` — and every branch is a case that can be wrong. The probe's sentinel list accepts an element into an empty list through the same path as any other insert, and no conditional exists to test.

That is the kind of claim that is easy to make and hard to measure: the win is in the absence of code paths, not in nanoseconds. What *can* be measured is the deletion that needs a predecessor, which is the next section.

## Positions: the ADT that makes O(1) deletion usable

The book's diagnosis of why an index is the wrong parameter for a linked structure is exact: "an index is not convenient for linked lists as there is no efficient way to find the jth element" (GTG p. 273). L10 measured that at 30,542×. So the positional list replaces the index with a token:

> "A position p is unaffected by changes elsewhere in a list; the only way in which a position becomes invalid is if an explicit command is issued to delete it." (GTG p. 279)

A position wraps a node reference. Given one, deletion is "the neighbors of the node to be deleted are linked directly to each other, thereby bypassing the deleted node from the list" (GTG p. 275) — four pointer writes, O(1).

```console
== a position is a token the list cannot invalidate
   delete 10,000 held positions:     1.46 ms
   delete 10,000 middle indices:    10.05 ms  (7x slower)
```

Deleting 10,000 elements while holding their positions took 1.46 ms; deleting 10,000 elements by index (from the middle of a shrinking list) took 10.05 ms. The **7×** gap is smaller than the asymptotic story would suggest — O(1) per operation against O(n) — because by the end the list is half empty and `pop` from the middle moves only what remains, and because `memmove` over contiguous memory is extremely fast. This is a recurring theme of the level: the asymptotic difference is real, but you must measure to know whether it is 7× or 30,000× on the sizes you actually run.

## Sorting a positional list: the book's insertion sort, measured

GTG's Section 7.5 reimplements insertion sort over the positional list: "we develop an implementation that operates on a PositionalList, relying on the same high-level algorithm" (GTG p. 285). The algorithm is O(n²) whatever container it runs on, and the probe isolates the algorithm from the container:

```console
== insertion sort on a positional list: the book's Section 7.5
      n   insertion sort   list.sort()    ratio  sort doubling
   1000         13.06 ms       0.08 ms     170x            for 2x n
   2000         50.95 ms       0.18 ms     287x       3.9x for 2x n
   4000        210.23 ms       0.41 ms     510x       4.1x for 2x n
   8000        869.57 ms       0.94 ms     928x       4.1x for 2x n
```

**3.9×, 4.1×, 4.1×** for each doubling — the signature of n². Timsort's column grows by about 2× per doubling, which is n log n behaving like n over this range. At n = 8,000 the ratio is **928×**.

Two lessons follow. The first is the level's recurring one: a correct algorithm can be three orders of magnitude from the right one, and the container is not the reason here — the algorithm is. The second is that GTG's positional list version and a plain list version of the same algorithm are within a constant factor of each other, because insertion sort's work is dominated by comparisons and shifts, not by how the elements are stored. Chapter 3 of TADM makes the same point in the other direction: changing the data structure changes the complexity only when the operation you are changing is the one the loop spends its time in.

## A deque built from real nodes

L09's deque was a black box. Now the same structure can be built and compared:

```console
== the same deque, built by hand
   n=  50000: hand-built deque   25.64 ms | collections.deque   2.50 ms | 10.3x
   n= 100000: hand-built deque   57.95 ms | collections.deque   5.52 ms | 10.5x
```

The hand-built version — sentinels, `insert_between`, `delete_node` — is **10×** slower at both sizes, with the ratio flat, which is exactly what L10 predicted: the complexity is identical and the constant is C versus Python. A `deque` groups several elements per block, so most pointer hops stay inside one cache line; a Python node hop is an interpreter dispatch plus a likely cache miss.

## Divergences and caveats

| The book | Here |
| --- | --- |
| `DoublyLinkedBase` with `_Node` nested and a `__dict__` | Measured with `__slots__`: 40 B per node, 87.9 B traced |
| Sentinel nodes described as "slight extra space" | Two nodes per list, independent of size — confirmed; the cost is the *second pointer per element*, not the sentinels |
| Insertion sort on a positional list | Measured against `sorted()`: 928× at n = 8,000, with quadratic doubling ratios |
| Positions as `_Node` subclasses | Implemented as a separate `Position` wrapper to keep the token semantics |
| The book's `sort()` returns a new list | `sorted()` used for the comparison; the in-place `list.sort()` is faster still |

## Limits of this lesson

- **No full `PositionalList` API** — `add_before`, `add_after`, `find`, `delete` on an unknown position are exercised only through the operations measured.
- **Position invalidation is not tested** by using a position after deleting its node; the probe deletes each position once.
- **The 7× index-deletion gap is size-dependent** and would widen at larger `n`; the lesson says so rather than claiming the asymptotic.
- **No cycle detection or comparison of `None`-terminated and sentinel-terminated lists** — L12's exercises take that up.
- **No memory measurement of a position object**, which is one extra allocation per element in this implementation.

## Connections

- **L10** is the singly linked list; this lesson is what its asymmetry costs.
- **L09** described the deque and measured `collections.deque`; here the same structure is built from nodes and lands 10× behind.
- **L12** covers the remaining linked-list operations (cycle detection, reversing, `find`) and the array-versus-link decision.
- **L14, L22** use doubly linked nodes for tree and search-tree internals.
- **L30** revisits insertion sort's quadratic behaviour with a proper growth fit.

## Questions this lesson should let you answer

1. Why can a singly linked list not delete an arbitrary node given only that node?
2. What does the second pointer cost, in bytes and as a percentage?
3. Why is drain-from-the-tail quadratic on a singly linked list and linear on a doubly linked one?
4. What do sentinels remove from the code, and what do they cost?
5. Why is an index the wrong handle for a linked list?
6. What makes a position a valid handle where an index is not?
7. How do you unlink a node, in pointer writes?
8. Why is insertion sort's doubling ratio about 4 while Timsort's is about 2?
9. Why is a hand-built deque 10× slower than `collections.deque` at the same complexity?
10. Where does the 7× gap for index deletion come from, and why is it not 30,000×?

## Exercises

1. Build 100,000 singly and doubly linked nodes and compare traced memory.
2. Drain both from the tail at three sizes and show the doubling ratios.
3. Implement `insert_between` and explain why it needs no empty-list case.
4. Implement a `Position` wrapper and delete 10,000 elements by position.
5. Delete 10,000 elements by index and explain the difference in ratio.
6. Implement insertion sort over a doubly linked list and compare with the array version.
7. Implement `add_before` and `add_after` and argue what each needs from the node.
8. Build a deque from sentinel nodes and race it against `collections.deque`.
9. Delete a node, then use a stale position holding it; describe what happens.
10. Add a `prev` pointer to L10's `SinglyQueue` and re-run its benchmark.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| Asymmetry is the limitation | GTG p. 270 | "there are limitations that stem from the asymmetry of a singly linked list." |
| Node-only deletion is impossible | GTG p. 270 | "we cannot efficiently delete an arbitrary node from an interior position of the list if only given a reference to that node" |
| Sentinels simplify | GTG p. 271 | "the slight extra space devoted to the sentinels greatly simplifies the logic of our operations." |
| Unified insertion | GTG p. 271 | "we can treat all insertions in a unified manner, because a new node will always be placed between a pair of existing nodes." |
| Index is the wrong handle | GTG p. 273 | "an index is not convenient for linked lists as there is no efficient way to find the jth element" |
| Unlinking | GTG p. 275 | "the neighbors of the node to be deleted are linked directly to each other, thereby bypassing the deleted node from the list" |
| Position semantics | GTG p. 279 | "A position p is unaffected by changes elsewhere in a list; the only way in which a position becomes invalid is if an explicit command is issued to delete it." |
| Sorting a positional list | GTG p. 285 | "we develop an implementation that operates on a PositionalList, relying on the same high-level algorithm" |

All eight quotes are verified against the PDFs' own page labels by `python3 scripts/data/verify-lesson-citations.py --course level-05-data-structures`. The transcript is `docs/level-05-data-structures/probes/L11-doubly-linked.py`. TADM is not quoted in this lesson: its 3.1 section stops at the singly linked list, and its treatment of doubly linked lists is one sentence on p. 72 that L10 already covers.
