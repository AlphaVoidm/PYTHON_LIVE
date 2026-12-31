# Linked lists: what the array gives up

GTG opens its chapter on linked lists with a careful concession:

> "Python's list class is highly optimized, and often a great choice for storage." (GTG p. 256)

and then three specific complaints. The third is the one this level has been circling since L07: "Insertions and deletions at interior positions of an array are expensive." (GTG p. 256) The first two are inherited from L06 — slack space and amortised bounds.

TADM gives the counter-proposal in a single paragraph, and it is a warning as much as a description:

> "This means that much of the space used in linked data structures is devoted to pointers, not data." (TADM p. 72)

Both books are right, and the measurements below show exactly how much each is right by.

## The structure

> "The first and last node of a linked list are known as the head and tail of the list, respectively." (GTG p. 257)

> "A linked list's representation in memory relies on the collaboration of many objects." (GTG p. 257)

That collaboration is the whole design: an array is one allocation with arithmetic between elements; a linked list is one allocation *per element*, with a pointer between them. "The three basic operations supported by lists are searching, insertion, and deletion." (TADM p. 72) — note that "indexing" is not on TADM's list. That omission is the entire cost model.

## What a node costs

```console
$ python3 docs/level-05-data-structures/probes/L10-linked-lists.py
== what a node costs
   plain class node   100,000 nodes:  11.99 MB  (119.9 B per node)
   __slots__ node     100,000 nodes:   7.99 MB  ( 79.9 B per node)
   list of ints       100,000 items:  3.99 MB  ( 39.9 B per item)
   Node object itself: 56 B, slotted: 48 B
```

A hundred thousand integers cost **3.99 MB** in a list and **7.99 MB** in a linked list of `__slots__` nodes — twice as much, for the same integers. The `getsizeof` line explains the gap: a node object is 48 bytes (two references plus the object header), but the *traced* cost is 79.9 bytes because each node also drags an allocator block. Without `__slots__`, the node acquires a `__dict__` and the cost jumps to **119.9 bytes** — three times the list, which is TADM's "much of the space… devoted to pointers, not data" made numeric.

The integers themselves are shared: `0…99,999` are way past the small-int cache (L01), so each int object is counted once in both columns. The 40-byte gap is pure structure.

## The one clear win: inserting at the front

```console
== inserting at the front: the linked list's one clear win
      n    list insert(0)   linked add_first   ratio
  10000        3264 ns/op           180 ns/op     18x
  20000        6327 ns/op           200 ns/op     32x
  40000       12782 ns/op           218 ns/op     59x
```

`list.insert(0)` doubles when `n` doubles (3,264 → 6,327 → 12,782 ns): it shifts. `add_first` is flat at 180–218 ns: it writes one pointer. The ratio grows without bound because one column is O(n) and the other O(1) — this is the mirror image of L07's table, where the array won every row that did not involve the front.

The book's account of the operation is one sentence: "we can efficiently insert and delete elements in constant time only at the head" (GTG p. 261) — and the word *only* is doing work, as the next measurement shows.

## The one clear loss: reaching the middle

```console
== reaching the middle: the linked list's one clear loss
   n= 100000 list[ 50000]      27 ns | walk to middle     830122 ns |     30542x
   n= 200000 list[100000]      27 ns | walk to middle    1595771 ns |     58992x
   n= 400000 list[200000]      25 ns | walk to middle    3462945 ns |    136998x
```

Reading the middle element costs **27 ns** in a list and **0.83 ms** in a linked list at n = 100,000 — a factor of **30,542**, rising to 136,998 as `n` grows. The list's column is constant (address arithmetic); the linked column doubles with `n` (a pointer walk). At n = 400,000, one indexed read of the middle takes longer than summing the entire array.

This is the trade the books describe as symmetrical and the measurements show as not symmetrical at all: the array's O(1) index is a property of its layout, while the linked list's O(1) front insert is a property of its pointers. Neither can borrow the other's.

## Same complexity, different constant: scanning

Iteration is O(n) for both. The constants are not close:

```console
== scanning: same big-O, different constant
   n=  100000: list sum     0.34 ms | linked walk     4.86 ms | 14.4x slower
   n=1000000: list sum     4.43 ms | linked walk    50.03 ms | 11.3x slower
```

**11–14×** slower to add up the same integers, at the same asymptotic cost. The reason is L05's and L08's subject: a list scan walks contiguous memory, so the CPU's prefetcher sees the next element before it is asked for; a linked walk follows a pointer to a random address for every element, and each hop is a cache miss that the prefetcher cannot predict.

This is the measurement that makes "big-O hides constants" concrete rather than rhetorical. If the level's earlier lessons taught that an O(n) operation can be 10× another O(n) operation, this is the row where it happens for the most ordinary operation there is.

## A queue from nodes: constant time, still slower than `deque`

L09's list-as-queue was quadratic. A linked list with a head *and* a tail fixes that properly:

```console
== a queue built from nodes: constant time, no shifting
       n   linked queue     deque   doubling
   20000        6.64 ms   0.94 ms              deque   7.1x faster
   40000       13.79 ms   1.94 ms       2.1x   deque   7.1x faster
   80000       29.64 ms   4.22 ms       2.1x   deque   7.0x faster
  160000       64.29 ms   7.82 ms       2.2x   deque   8.2x faster
```

The doubling column is the point: **2.1×, 2.1×, 2.2×** for 2× the work — linear, not quadratic. The linked queue satisfies the ADT at both ends, which the array could not.

But it is still **7–8× slower** than `collections.deque` at every size, and the ratio does not shrink. A deque is the same idea — a linked structure of blocks — implemented in C, with several elements per block so that most hops stay inside one cache line. Hand-written Python nodes pay an interpreter dispatch per hop and a cache miss per element.

So the honest answer to "should I implement a queue with nodes?" is: yes, if you are writing the structure to understand it; no, if you are writing code. The measurement quantifies why the second answer exists.

## A negative result: the collector does not care

My first run of this probe reported a nonsensical 107 ms for the 80,000-element queue. The obvious suspect was the cyclic garbage collector walking a heap full of live node objects, so the probe now tests that directly:

```console
== the same queue inside a heap full of live nodes
   live nodes: 1,000,000
   linked queue, n=40,000, with 1M live nodes:    14.13 ms
   linked queue, n=40,000, heap cleaned:          13.68 ms  (1.0x faster)
   linked queue, n=40,000, 1M live nodes, gc off:  13.08 ms
```

A million live nodes cost the queue about **3%**, not 8×. The reason is that gen-0 collections only scan the *young* generation, so a million long-lived nodes are mostly invisible to the collector. The suspect was wrong, and the earlier number was measurement noise resolving into a clean linear series. Recording the refutation is more useful than deleting it: this is the third time in the level that a plausible performance story did not survive its own measurement.

## What the linked list cannot do

The singly linked list has one asymmetry that the books state and every implementation trips over: from the tail you cannot reach the node before it. GTG's own queue implementation sidesteps this by aligning the front with the head (GTG p. 264), so `dequeue` removes from the head and `enqueue` appends at the tail — both O(1) — and no operation ever needs the tail's predecessor. Deleting the *last* element still requires a walk from the head, which is why `remove_last` is not an O(1) operation on a singly linked list. L11 adds the `prev` links that fix it, at the cost of one more pointer per node — visible in the memory table as the difference between 79.9 and roughly 96 bytes.

## Divergences and caveats

| The book | Here |
| --- | --- |
| `Node` as a nested class with `__dict__` | Measured both with and without `__slots__`: 119.9 vs 79.9 bytes |
| GTG's amortised O(1) claims for the array | Reproduced in L06 as 1.125–2.0 growth multipliers with 56,084 slots of slack |
| Book figures of pointer diagrams | The probes measure the resulting cost rather than drawing the arrows |
| Linked lists as a way to avoid "wasted" array space | Measured: the linked list uses *more* memory, not less, in Python |
| `deque` as a linked structure | Treated as the C implementation it is; 7–8× faster than Python nodes |

## Limits of this lesson

- **No doubly linked list yet** — L11 adds `prev` and measures what it costs.
- **No index-based `__getitem__`** on the linked class beyond the walk measured here.
- **Insertion in the middle is not measured separately**; it is the sum of a walk (measured) and a pointer write (measured at the front).
- **The cache explanation is inferred** from the constant-factor gap, not instrumented; L29 counts misses.
- **Node sizes are CPython-specific**; the ratios are not.

## Connections

- **L05–L08** explain why the array scan wins: contiguous storage and the prefetcher.
- **L09** is the ADT; this lesson is the second implementation of it, and the one that makes the queue's front removal O(1).
- **L11** adds backward links, positions, and the operations that need them.
- **L12** measures the same structures at scale, and revisits the memory head-count.
- **L14, L22** build trees out of exactly these nodes.

## Questions this lesson should let you answer

1. What are GTG's three complaints about Python's list, and which one is L07's subject?
2. What does TADM mean by "pointers, not data", and how much memory is it here?
3. Why does a `__dict__` cost a node 40 bytes, and what removes it?
4. Why is `add_first` flat while `list.insert(0)` doubles?
5. Why is a middle read 30,000× slower on a linked list?
6. Why is a linked scan 11× slower than a list scan at the same big-O?
7. How does a linked queue achieve O(1) at both ends where a list could not?
8. Why is `deque` still 7× faster than the hand-written node queue?
9. Why did the garbage collector turn out to be innocent?
10. What operation on a singly linked list is still O(n) even with a tail pointer?

## Exercises

1. Build 100,000 nodes with and without `__slots__` and compare traced memory.
2. Time `list.insert(0)` and `add_first` at three sizes and show one column doubling.
3. Read the middle element from a list and a linked list and compute the ratio.
4. Sum 1M integers both ways and report the constant-factor gap.
5. Implement a linked queue with head and tail and show the doubling ratios.
6. Implement `remove_last` and measure it against `remove_first`.
7. Add a `__len__` counter and argue why it must be maintained rather than computed.
8. Reverse a linked list in place with three pointers and time it against `list.reverse()`.
9. Add `prev` pointers and re-measure the node cost.
10. Explain why the deque's block layout beats one-node-per-element.

## Claims and where they come from

| Claim | Source | Verbatim |
| --- | --- | --- |
| The list is usually right | GTG p. 256 | "Python's list class is highly optimized, and often a great choice for storage." |
| Interior insertion is expensive | GTG p. 256 | "Insertions and deletions at interior positions of an array are expensive." |
| Head and tail | GTG p. 257 | "The first and last node of a linked list are known as the head and tail of the list, respectively." |
| Many objects collaborate | GTG p. 257 | "A linked list's representation in memory relies on the collaboration of many objects." |
| No fixed size | GTG p. 258 | "An important property of a linked list is that it does not have a predetermined fixed size; it uses space proportionally to its current number of elements." |
| Constant time at the head only | GTG p. 261 | "we can efficiently insert and delete elements in constant time only at the head" |
| Queue orientation | GTG p. 264 | "we must be able to enqueue elements at the back, and dequeue them from the front" |
| Pointers, not data | TADM p. 72 | "This means that much of the space used in linked data structures is devoted to pointers, not data." |
| The three list operations | TADM p. 72 | "The three basic operations supported by lists are searching, insertion, and deletion." |

All nine quotes are verified against the PDFs' own page labels by `python3 scripts/data/verify-lesson-citations.py --course level-05-data-structures`. The transcript is `docs/level-05-data-structures/probes/L10-linked-lists.py`; the byte counts and nanosecond figures are this machine's, the ratios are the lesson.
